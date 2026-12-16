import test from "node:test";
import assert from "node:assert/strict";
import { initialValues, validateForm } from "../src/utils/form.ts";

test("只取可编辑字段，并恢复原有分类、标签与流派", () => {
  const fields = ["categoryId", "tagIds", "genreIds"].map(key => ({ key }));
  const row = { id: "ignored", category: {id:"c"}, tags:[{id:"t"}], genres:[{id:"g"}] };
  assert.deepEqual(initialValues(fields,row), {categoryId:"c",tagIds:["t"],genreIds:["g"]});
});

test("必填判断接受零分和关闭状态", () => {
  const fields = [{key:"rating",type:"number",required:true},{key:"published",type:"switch",required:true}];
  assert.equal(validateForm(fields,initialValues(fields)), "");
  assert.equal(validateForm([{key:"name",label:"名称",required:true}],{name:"  "}),"名称不能为空");
});
