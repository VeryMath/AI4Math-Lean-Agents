import Lean

open Lean Parser

-- 只读取语法树，不执行待审文件中的命令或导入。
private partial def tokens (stx : Syntax) : Array String := Id.run do
  if stx.isAtom then return #[stx.getAtomVal]
  if stx.isIdent then return #[stx.getId.toString]
  if stx.isOfKind ``Command.docComment then return #[]
  return stx.getArgs.flatMap tokens

private def signature (cmd : Syntax) : Option (String × String) := do
  let decl := if cmd.isOfKind `lemmaCmd then mkNullNode (cmd.getArgs.extract 1) else cmd[1]
  guard (cmd.isOfKind ``Command.declaration || cmd.isOfKind `lemmaCmd)
  guard (decl[1].isOfKind ``Command.declId)
  let name := decl[1][0].getId.toString
  let parts := if decl[2].isOfKind ``Command.declSig || decl[2].isOfKind ``Command.optDeclSig
    then decl.getArgs.extract 0 3 else decl.getArgs
  return (name, String.intercalate " " ((tokens cmd[0]) ++ parts.flatMap tokens).toList)

private partial def forbidden (stx : Syntax) (map : FileMap) : Array Json := Id.run do
  let word := if stx.isIdent then stx.getId.toString else stx.getAtomVal
  if (stx.isAtom && ["sorry", "admit", "axiom"].contains word) ||
      (stx.isIdent && ["sorryAx", "_root_.sorryAx"].contains word) then
    let line := (map.toPosition (stx.getPos?.getD 0)).line
    return #[Json.mkObj [("kind", toJson word), ("line", toJson line)]]
  return stx.getArgs.flatMap fun arg => forbidden arg map

private def inspectSource (env : Environment) (source : String) : IO Json := do
  let tree ← Parser.testParseModule env "review" source
  let mut decls := #[]
  let mut ctx := #[tokens tree.raw[0]]
  let mut scopes := []
  for cmd in tree.raw[1].getArgs do
    if cmd.isOfKind ``Command.«end» then
      let previous :: rest := scopes | throw (IO.userError "unmatched end")
      ctx := previous
      scopes := rest
    else if cmd.isOfKind ``Command.namespace || cmd.isOfKind ``Command.section then
      scopes := ctx :: scopes
      ctx := ctx.push (tokens cmd)
    else if cmd.isOfKind ``Command.variable || cmd.isOfKind ``Command.include ||
            cmd.isOfKind ``Command.omit || cmd.isOfKind ``Command.open then
      ctx := ctx.push (tokens cmd)
    else if let some (name, header) := signature cmd then
      decls := decls.push (Json.mkObj [("name", toJson name), ("header", toJson header),
        ("context", toJson ctx)])
    else if cmd.find? (fun node => node.isOfKind ``Command.declId) |>.isSome then
      -- 嵌套声明需要整体保留，避免漏掉命令内部的目标。
      decls := decls.push (Json.mkObj [("name", toJson cmd.getKind.toString),
        ("header", toJson (String.intercalate " " (tokens cmd).toList)), ("context", toJson ctx)])
  return Json.mkObj [("declarations", toJson decls),
    ("forbidden", toJson (forbidden tree.raw (FileMap.ofString source)))]

def main : IO Unit := do
  initSearchPath (← findSysroot)
  let env ← importModules #[{module := `Lean}] {} (loadExts := true)
  -- Mathlib 的 lemma 采用与 theorem 相同的签名和证明语法。
  let (env, messages) ← Elab.process
    "open Lean Parser\nsyntax (name := lemmaCmd) declModifiers \"lemma \" declId declSig declVal : command" env {}
  if messages.hasErrors then throw (IO.userError "failed to register lemma syntax")
  let input ← IO.ofExcept (Json.parse (← (← IO.getStdin).readToEnd))
  let sources : Array String ← IO.ofExcept (fromJson? input)
  IO.println (toJson (← sources.mapM (inspectSource env))).compress
