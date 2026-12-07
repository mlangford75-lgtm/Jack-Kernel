"""Opt-in Windows managed-session adapter.

Only an explicitly disposable, separately owned session may use this module.
It is not a native executor admission channel or proof of filesystem containment. The
job is unnamed, non-breakaway, and bound to a trusted bootstrap BEFORE the
stock harness is started. No PID is used to terminate a process.
"""
from __future__ import annotations

import asyncio
from contextlib import contextmanager
import ctypes
from ctypes import wintypes
import os
from pathlib import Path
import subprocess
import sys
import time


class _BasicLimits(ctypes.Structure):
    _fields_ = [
        ("PerProcessUserTimeLimit", ctypes.c_longlong),
        ("PerJobUserTimeLimit", ctypes.c_longlong),
        ("LimitFlags", wintypes.DWORD),
        ("MinimumWorkingSetSize", ctypes.c_size_t),
        ("MaximumWorkingSetSize", ctypes.c_size_t),
        ("ActiveProcessLimit", wintypes.DWORD),
        ("Affinity", ctypes.c_size_t),
        ("PriorityClass", wintypes.DWORD),
        ("SchedulingClass", wintypes.DWORD),
    ]


class _IoCounters(ctypes.Structure):
    _fields_ = [(name, ctypes.c_ulonglong) for name in (
        "ReadOperationCount", "WriteOperationCount", "OtherOperationCount",
        "ReadTransferCount", "WriteTransferCount", "OtherTransferCount")]


class _ExtendedLimits(ctypes.Structure):
    _fields_ = [
        ("BasicLimitInformation", _BasicLimits),
        ("IoInfo", _IoCounters),
        ("ProcessMemoryLimit", ctypes.c_size_t),
        ("JobMemoryLimit", ctypes.c_size_t),
        ("PeakProcessMemoryUsed", ctypes.c_size_t),
        ("PeakJobMemoryUsed", ctypes.c_size_t),
    ]


class _Accounting(ctypes.Structure):
    _fields_ = [
        ("TotalUserTime", ctypes.c_longlong),
        ("TotalKernelTime", ctypes.c_longlong),
        ("ThisPeriodTotalUserTime", ctypes.c_longlong),
        ("ThisPeriodTotalKernelTime", ctypes.c_longlong),
        ("TotalPageFaultCount", wintypes.DWORD),
        ("TotalProcesses", wintypes.DWORD),
        ("ActiveProcesses", wintypes.DWORD),
        ("TotalTerminatedProcesses", wintypes.DWORD),
    ]


def _kernel32():
    if os.name != "nt":
        raise RuntimeError("Windows managed-session scope is not supported on this OS")
    api = ctypes.WinDLL("kernel32", use_last_error=True)
    signatures = {
        "CreateJobObjectW": ([ctypes.c_void_p, wintypes.LPCWSTR], wintypes.HANDLE),
        "SetInformationJobObject": ([wintypes.HANDLE, ctypes.c_int,
                                    ctypes.c_void_p, wintypes.DWORD], wintypes.BOOL),
        "QueryInformationJobObject": ([wintypes.HANDLE, ctypes.c_int,
                                      ctypes.c_void_p, wintypes.DWORD,
                                      ctypes.POINTER(wintypes.DWORD)], wintypes.BOOL),
        "GetCurrentProcess": ([], wintypes.HANDLE),
        "DuplicateHandle": ([wintypes.HANDLE, wintypes.HANDLE, wintypes.HANDLE,
                             ctypes.POINTER(wintypes.HANDLE), wintypes.DWORD,
                             wintypes.BOOL, wintypes.DWORD], wintypes.BOOL),
        "OpenProcess": ([wintypes.DWORD, wintypes.BOOL, wintypes.DWORD], wintypes.HANDLE),
        "IsProcessInJob": ([wintypes.HANDLE, wintypes.HANDLE,
                            ctypes.POINTER(wintypes.BOOL)], wintypes.BOOL),
        "TerminateJobObject": ([wintypes.HANDLE, wintypes.UINT], wintypes.BOOL),
        "CloseHandle": ([wintypes.HANDLE], wintypes.BOOL),
    }
    for name, (args, result) in signatures.items():
        function = getattr(api, name)
        function.argtypes = args
        function.restype = result
    return api


# The bootstrap inherits ONLY an assignment-rights duplicate of this job
# handle (plus the redirected stdio). It joins the job using its own process
# handle, closes the duplicate and starts stock Codex only after success.
# No privileged credential, kernel callback or writable job handle is given
# to the model. Isolated Python startup excludes site and environment hooks.
_BOOTSTRAP = """
import ctypes, subprocess, sys
from ctypes import wintypes
api = ctypes.WinDLL("kernel32", use_last_error=True)
api.GetCurrentProcess.argtypes = []
api.GetCurrentProcess.restype = wintypes.HANDLE
api.AssignProcessToJobObject.argtypes = [wintypes.HANDLE, wintypes.HANDLE]
api.AssignProcessToJobObject.restype = wintypes.BOOL
api.CloseHandle.argtypes = [wintypes.HANDLE]
api.CloseHandle.restype = wintypes.BOOL
handle = int(sys.argv[1])
joined = api.AssignProcessToJobObject(handle, api.GetCurrentProcess())
closed = api.CloseHandle(handle)
if not joined or not closed:
    sys.exit(125)
sys.exit(subprocess.run(sys.argv[2:], check=False, close_fds=True).returncode)
"""


class WindowsSessionScope:
    """Host-owned session scope; termination requires an explicit caller.

    Kill-on-close is restricted to disposable, opt-in owned sessions.
    The job does not allow breakaway and has no resource quotas. Job membership
    is not proof of the behavior of brokered/remote execution surfaces.
    """

    def __init__(self):
        self._api = _kernel32()
        self._handle = self._api.CreateJobObjectW(None, None)
        if not self._handle:
            raise ctypes.WinError(ctypes.get_last_error())
        self._launched = False
        try:
            limits = _ExtendedLimits()
            limits.BasicLimitInformation.LimitFlags = 0x00002000  # KILL_ON_JOB_CLOSE
            if not self._api.SetInformationJobObject(
                    self._handle, 9, ctypes.byref(limits), ctypes.sizeof(limits)):
                raise ctypes.WinError(ctypes.get_last_error())
        except BaseException:
            self.close()
            raise

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()

    def _require_handle(self):
        if not self._handle:
            raise RuntimeError("Managed session scope is closed")
        return self._handle

    def close(self):
        if self._handle:
            if not self._api.CloseHandle(self._handle):
                raise ctypes.WinError(ctypes.get_last_error())
            self._handle = None

    @contextmanager
    def _bootstrap_arguments(self, command):
        """One assignment-only handle for one trusted bootstrap.

        Use only in a host process that owns the launch; do not mix with
        unrelated concurrent inheritable-handle subprocess launchers.
        """
        if self._launched:
            raise RuntimeError("A session scope cannot be reused")
        self._launched = True
        executable = getattr(sys, "_base_executable", sys.executable)
        if not isinstance(executable, str) or not Path(executable).is_absolute() or not Path(executable).is_file():
            raise RuntimeError("Trusted base Python interpreter unavailable")
        current = self._api.GetCurrentProcess()
        duplicate = wintypes.HANDLE()
        if not self._api.DuplicateHandle(
                current, self._require_handle(), current, ctypes.byref(duplicate),
                0x0001, False, 0):  # JOB_OBJECT_ASSIGN_PROCESS only
            raise ctypes.WinError(ctypes.get_last_error())
        try:
            handle = duplicate.value
            startup = subprocess.STARTUPINFO()
            startup.lpAttributeList = {"handle_list": [handle]}
            os.set_handle_inheritable(handle, True)
            try:
                yield [executable, "-I", "-S", "-c", _BOOTSTRAP, str(handle), *command], startup
            finally:
                os.set_handle_inheritable(handle, False)
        finally:
            if not self._api.CloseHandle(duplicate):
                raise ctypes.WinError(ctypes.get_last_error())

    async def launch(self, command, *, cwd, env):
        """Start the qualification bootstrap with redirected app-server IO."""
        with self._bootstrap_arguments(command) as (args, startup):
            return await asyncio.create_subprocess_exec(
                *args, cwd=cwd, env=env, startupinfo=startup, close_fds=True,
                stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.DEVNULL, limit=2 * 1024 * 1024)

    def launch_foreground(self, command, *, cwd, env):
        """Start an opt-in foreground stock CLI in a separate console.

        The trusted bootstrap joins the job before starting the PowerShell
        host and native CLI. No fallback outside the owned job. Interactive
        console compatibility still requires separate live qualification.
        """
        with self._bootstrap_arguments(command) as (args, startup):
            return subprocess.Popen(
                args, cwd=cwd, env=env, startupinfo=startup, close_fds=True,
                creationflags=subprocess.CREATE_NEW_CONSOLE)

    def settle_foreground(self, process, report):
        """Bound cleanup after exit or an explicit interruption of this session.

        The foreground caller already authorized disposal of this owned job.
        Native turn/interrupt is not implemented by this method. No PID is
        used for termination; a failed bootstrap may be stopped by its handle.
        """
        def wait_empty(seconds):
            deadline = time.monotonic() + seconds
            while self.active_count() or process.poll() is None:
                if time.monotonic() >= deadline:
                    return False
                time.sleep(0.1)
            return True

        report["owned_scope_members_before_close"] = self.active_count()
        graceful = wait_empty(5)
        report["owned_scope_forced_teardown"] = not graceful
        if not graceful:
            self.terminate_owned_scope()
            if not wait_empty(5):
                if self.active_count() == 0 and process.poll() is None:
                    report["unjoined_bootstrap_forced_stop"] = True
                    process.terminate()
                if not wait_empty(5):
                    raise RuntimeError("Owned foreground session failed to settle")
        report["owned_scope_members_after_close"] = self.active_count()
        report["foreground_returncode"] = process.wait(timeout=5)

    def active_count(self):
        accounting = _Accounting()
        if not self._api.QueryInformationJobObject(
                self._require_handle(), 1, ctypes.byref(accounting),
                ctypes.sizeof(accounting), None):
            raise ctypes.WinError(ctypes.get_last_error())
        return int(accounting.ActiveProcesses)

    def contains(self, pid):
        """Membership observation only. Never authorize termination by PID."""
        if type(pid) is not int or pid <= 0:
            return False
        process = self._api.OpenProcess(0x1000, False, pid)
        if not process:
            raise ctypes.WinError(ctypes.get_last_error())
        try:
            member = wintypes.BOOL()
            if not self._api.IsProcessInJob(
                    process, self._require_handle(), ctypes.byref(member)):
                raise ctypes.WinError(ctypes.get_last_error())
            return bool(member.value)
        finally:
            self._api.CloseHandle(process)

    def terminate_owned_scope(self):
        """Terminate only the unnamed job created by this instance."""
        if not self._api.TerminateJobObject(self._require_handle(), 1):
            raise ctypes.WinError(ctypes.get_last_error())

    async def settle(self, process, report):
        """Close native input, then terminate residual owned members if needed.

        This is session teardown, NOT turn or operation-level cancellation.
        The caller has explicitly opted into disposal of this isolated session.
        """
        async def drain():
            while await process.stdout.read(65536):
                pass

        async def wait_empty(seconds):
            deadline = asyncio.get_running_loop().time() + seconds
            while self.active_count() or process.returncode is None:
                if asyncio.get_running_loop().time() >= deadline:
                    return False
                await asyncio.sleep(0.1)
            return True

        drain_task = asyncio.create_task(drain())
        try:
            report["owned_scope_members_before_close"] = self.active_count()
            process.stdin.close()
            graceful = await wait_empty(5)
            report["owned_scope_forced_teardown"] = not graceful
            if not graceful:
                self.terminate_owned_scope()
                if not await wait_empty(5):
                    # A bootstrap that never joined the job is not covered
                    # by job termination. Stop only our own subprocess handle.
                    # This is startup-failure cleanup, not scope qualification.
                    if self.active_count() == 0 and process.returncode is None:
                        report["unjoined_bootstrap_forced_stop"] = True
                        try:
                            process.terminate()
                        except ProcessLookupError:
                            pass
                    if not await wait_empty(5):
                        raise RuntimeError("Owned session scope failed to settle")
            await asyncio.wait_for(process.wait(), 5)
            report["owned_scope_members_after_close"] = self.active_count()
            report["app_server_returncode"] = process.returncode
            report["forced_app_server_stop"] = not graceful
        finally:
            drain_task.cancel()
            await asyncio.gather(drain_task, return_exceptions=True)