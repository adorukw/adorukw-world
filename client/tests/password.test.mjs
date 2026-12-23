import test from "node:test";
import assert from "node:assert/strict";
import { validateNewPassword } from "../src/modules/auth/utils/password.ts";

test("新密码按 Unicode 码点计数，允许中文、表情、空格与特殊符号", () => {
  for (const value of [" 中#😀'&! ", "！@#$%^&*", "😀".repeat(128)]) {
    assert.equal(validateNewPassword(value, value), "");
  }
  for (const value of ["😀".repeat(7), "😀".repeat(129), " ".repeat(8)]) {
    assert.ok(validateNewPassword(value, value));
  }
  assert.equal(validateNewPassword(" 中#😀'&! ", "中#😀'&!"), "两次输入的密码不一致");
});
