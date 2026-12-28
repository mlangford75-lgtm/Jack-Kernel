import assert from "node:assert/strict";
import {test} from "node:test";
import fs from "node:fs/promises";
import os from "node:os";
import path from "node:path";
import crypto from "node:crypto";
import {preserveNativeFileBeforeMutation} from "../Pi/jack-kernel.ts";

test("preserves existing bytes before native mutation, never mutates original", async () => {
  const base = await fs.mkdtemp(path.join(await fs.realpath(os.tmpdir()), "jack-recycle-"));
  try {
    const workspace = path.join(base, "workspace");
    const root = path.join(base, "private");
    await fs.mkdir(workspace);
    await fs.mkdir(root, {mode:0o700});
    const file = path.join(workspace,"demo.bin");
    const original = crypto.randomBytes(1024*1024+37);
    await fs.writeFile(file, original);
    const result = await preserveNativeFileBeforeMutation(root,workspace,"demo.bin","call-1");
    assert.equal(result.status,"captured");
    const entry = path.join(root,result.id);
    const record = JSON.parse(await fs.readFile(path.join(entry,"record.json"),"utf8"));
    assert.equal(record.call_id,"call-1");
    assert.equal(record.capture_state,"pre_execution_snapshot");
    assert.equal(record.sha256,crypto.createHash("sha256").update(original).digest("hex"));
    assert.equal(record.size,original.length);
    assert.deepEqual(await fs.readFile(file),original);
    await fs.writeFile(file,"new");
    assert.deepEqual(await fs.readFile(path.join(entry,"payload")),original);
    assert.equal((await preserveNativeFileBeforeMutation(root,workspace,"new.txt","call-2")).status,"no_original");
    await assert.rejects(preserveNativeFileBeforeMutation(root,workspace,"../private","call-3"));
    await assert.rejects(preserveNativeFileBeforeMutation(workspace,workspace,"demo.bin","call-4"));
    if (process.platform !== "win32") {
      await fs.symlink(file,path.join(workspace,"linked"));
      await assert.rejects(preserveNativeFileBeforeMutation(root,workspace,"linked","call-5"));
    }
    assert.equal((await fs.readdir(root)).length,1);
  } finally { await fs.rm(base,{recursive:true,force:true}); }
});
