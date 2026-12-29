// Check that a TypeScript module of web/ split into several files says what it said before (WP0.1151 D2).
//
//   node .claude/scripts/same_tree.mjs <ref> <old file>=<new file>[,<new file>...]... [--cut <function>]
//
// It is `same_tree.py --moved` for TypeScript, read with the compiler that web/ installs (`uv run just web` first).
// Name every file that now holds a part of the old one, the old path among them where it still exists, and give
// one `<old file>=...` for each module that the same change splits. Each top-level declaration of the old file at
// `<ref>`, a class by its members, is looked for in the new files, and each one missing, new, held twice or
// different is printed with its text or its difference, then a count. Exit status is 1 on any finding.
//
// Every identifier is resolved by the compiler and compared by what it names: `@x` is a name of the split module,
// `x‹m›` one imported from `m`, and any other is written as it stands. So a part that takes a name from another
// module, or that reads a local of the same name, differs. Comments, layout, `export` and the names an import line
// takes are not compared. Directive comments are, by their number. What runs as a module loads, or as a class makes
// its fields, is compared by its order within one file, and a load's statement that another file now holds is named.
// The order in which the files themselves load is not compared: read the import lines for it.
//
// `--cut <function>` is for one long function whose body is shared out. Each statement of its body is then looked for
// by itself, in what is left of the function, in a class that the split adds and in functions that take that class.
// `this.x` and `<parameter>.x` of such a class are read as the variable `x` of the old body, and the parameter that
// hands the class on is passed over. A function of the body may be an arrow function in one place and a declaration
// in another, but no method of an added class, which would lose `this` where it is handed on. The statements that
// run as the function is entered are also compared by their order, and one in a part that nothing calls there is named.
// So is a variable or a statement of the body that a file now holds outside every function, because every call would
// then share it.

import { execFileSync } from "node:child_process";
import { mkdtempSync, rmSync, symlinkSync } from "node:fs";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import path from "node:path";
import { pathToFileURL } from "node:url";

const git = (...args) => execFileSync("git", args, { encoding: "utf-8", maxBuffer: 1 << 28 });
const ROOT = git("rev-parse", "--show-toplevel").trim();

const usage = () => {
  console.error("node .claude/scripts/same_tree.mjs <ref> <old file>=<new file>[,<new file>...]... [--cut <function>]");
  process.exit(2);
};

const argv = process.argv.slice(2);
const cutAt = argv.indexOf("--cut");
const CUT = cutAt < 0 ? null : (argv.splice(cutAt, 2)[1] ?? usage());
const [ref, ...given] = argv;
if (ref === undefined || given.length === 0 || given.some((each) => !/^[^=]+=[^=]+$/.test(each))) usage();
const groups = given.map((each) => {
  const [old, files] = each.split("=");
  return { old, files: files.split(",") };
});

const load = async (name) => {
  const found = createRequire(path.join(ROOT, "web/package.json")).resolve(name);
  return import(pathToFileURL(found).href);
};
const { API } = await load("typescript/unstable/sync");
const { SyntaxKind: K } = await load("typescript/unstable/ast");

const DIRECTIVE = /(?:biome-ignore|@ts-|@vite-ignore)[^\n*]*/g;
const FUNCTIONS = new Set([K.FunctionDeclaration, K.ArrowFunction, K.FunctionExpression]);
const TYPES = new Set([K.InterfaceDeclaration, K.TypeAliasDeclaration]);
const LITERALS = new Set([K.NumericLiteral, K.StringLiteral, K.NullKeyword, K.TrueKeyword, K.FalseKeyword]);
const JSX = new Set([K.JsxElement, K.JsxSelfClosingElement, K.JsxFragment]);
const DROPPED = Symbol("a parameter that hands the shared class on");

const childrenOf = (node) => {
  const found = [];
  node.forEachChild((child) => {
    found.push(child);
  });
  return found.sort((a, b) => a.pos - b.pos);
};
const walk = (node, visit) => {
  visit(node);
  for (const child of childrenOf(node)) walk(child, visit);
};
const words = (text) => text.replace(/\/\*[\s\S]*?\*\/|\/\/[^\n]*/g, " ").match(/[A-Za-z_$][\w$]*|[^\s\w]/g) ?? [];

/** One version of the split modules: the files of `root`, read as the old module or as its parts. */
class Side {
  constructor(root, isOld, before) {
    this.root = root;
    this.isOld = isOld;
    this.api = new API({ cwd: path.join(root, "web") });
    const project = this.api.updateSnapshot({ openProjects: [path.join(root, "web/tsconfig.json")] }).getProjects()[0];
    this.checker = project.checker;
    this.files = groups.flatMap((group) =>
      (isOld ? [group.old] : group.files).map((name) => {
        const file = project.program.getSourceFile(path.join(root, name));
        if (file === undefined) throw new Error(`${name} is not in web/'s program${isOld ? ` at ${ref}` : ""}`);
        return { name, file, group: group.old };
      }),
    );
    // What each file of the split is called on both sides: the old module's path.
    this.home = new Map(this.files.map(({ name, group }) => [name.replace(/\.tsx?$/, ""), group]));
    const classes = this.files.flatMap(({ file }) => file.statements.filter((s) => s.kind === K.ClassDeclaration));
    this.added = new Set(isOld ? [] : classes.filter((c) => !before.classes.has(c.name.text)).map((c) => c.name.text));
    this.classes = new Set(classes.map((c) => c.name.text));
    this.before = before;
    this.labels = new Map();
    this.resolve();
  }

  takesAdded(parameter) {
    return parameter.type?.kind === K.TypeReference && this.added.has(parameter.type.typeName.text);
  }

  /** Whether a function is a part's own, holding statements of the body that was cut up. */
  isWrapper(node) {
    return (
      !this.isOld &&
      node?.kind === K.FunctionDeclaration &&
      node.body !== undefined &&
      node.parent.kind === K.SourceFile &&
      !this.before.names.has(node.name.text) &&
      node.parameters.some((each) => this.takesAdded(each))
    );
  }

  isCut(node) {
    if (node?.kind !== K.FunctionDeclaration || node.body === undefined) return false;
    return node.parent.kind === K.SourceFile && node.name.text === CUT;
  }

  /** The module a file imports from, as the old module's path where it is one of the split's files. */
  source(file, specifier) {
    if (!specifier.startsWith(".")) return specifier;
    const at = path.posix.join(path.posix.dirname(path.relative(this.root, file.fileName)), specifier);
    return this.home.get(at) ?? at;
  }

  labelOf(symbol, text) {
    const declared = symbol?.declarations[0]?.resolve();
    if (declared === undefined) return text;
    const file = declared.getSourceFile();
    const held = this.files.find((each) => each.file === file || each.file.fileName === file.fileName);
    if (held === undefined) return text;
    const named = (home, name) => (home === held.group ? `@${name}` : `${name}‹${home}›`);
    if (declared.kind === K.ImportSpecifier) {
      const from = declared.parent.parent.parent.moduleSpecifier.text;
      return named(this.source(file, from), (declared.propertyName ?? declared.name).text);
    }
    if (declared.kind === K.ImportClause)
      return named(this.source(file, declared.parent.moduleSpecifier.text), "default");
    if (declared.kind === K.NamespaceImport)
      return named(this.source(file, declared.parent.parent.moduleSpecifier.text), "*");
    let at = declared;
    while (at.kind === K.BindingElement || at.kind === K.ObjectBindingPattern || at.kind === K.ArrayBindingPattern)
      at = at.parent;
    if (at.kind === K.VariableDeclaration) at = at.parent.parent;
    const within = at.parent;
    const inBody = (node) => this.isCut(node) || this.isWrapper(node);
    if (at.kind === K.Parameter && inBody(within)) return this.takesAdded(at) ? DROPPED : `@${text}`;
    if (at.kind === K.Parameter && this.takesAdded(at)) return DROPPED;
    const made = declared.kind === K.VariableDeclaration ? declared.initializer : undefined;
    if (made?.kind === K.NewExpression && this.added.has(made.expression.text)) return DROPPED;
    const inClass = within?.kind === K.Constructor ? within.parent : within;
    if (inClass?.kind === K.ClassDeclaration && this.added.has(inClass.name.text)) return `@${text}`;
    if (within?.kind === K.SourceFile) return `@${text}`;
    return within?.kind === K.Block && inBody(within.parent) ? `@${text}` : text;
  }

  resolve() {
    for (const { file } of this.files) {
      const nodes = [];
      walk(file, (node) => {
        if (node.kind === K.Identifier) nodes.push(node);
      });
      for (let k = 0; k < nodes.length; k += 500) {
        const some = nodes.slice(k, k + 500);
        this.checker.getSymbolAtLocation(some).forEach((symbol, i) => {
          const node = some[i];
          const short = node.parent.kind === K.ShorthandPropertyAssignment && node.parent.name === node;
          const meant = short ? this.checker.getShorthandAssignmentValueSymbol(node.parent) : symbol;
          this.labels.set(node, this.labelOf(meant, node.text));
        });
      }
    }
  }

  isShared(node) {
    if (node.kind === K.Identifier) return this.labels.get(node) === DROPPED;
    if (node.kind !== K.ThisKeyword) return false;
    let at = node.parent;
    while (at !== undefined && at.kind !== K.ClassDeclaration) at = at.parent;
    return at !== undefined && this.added.has(at.name?.text);
  }

  /** The tokens of a node, each name as what it stands for. */
  tokens(node, file) {
    const out = [];
    const text = file.text;
    const emit = (each) => {
      if (this.isShared(each)) out.push(DROPPED);
      else if (each.kind === K.Identifier) out.push(this.labels.get(each) ?? each.text);
      else if (each.kind === K.Parameter && this.takesAdded(each)) out.push(DROPPED);
      else if (each.kind === K.PropertyAccessExpression && this.isShared(each.expression)) emit(each.name);
      else if (isLaidOut(each)) emit(each.expression);
      else if (each.kind === K.ShorthandPropertyAssignment)
        out.push(each.name.text, ":", this.labels.get(each.name) ?? each.name.text);
      else if (each.kind === K.JsxText) {
        // The lines of a JSX text count without their margins, as the compiler joins them.
        const lines = text.slice(each.pos, each.end).split("\n");
        const said = lines
          .map((line, k) => (k > 0 ? line.trimStart() : line))
          .map((line, k) => (k < lines.length - 1 ? line.trimEnd() : line))
          .filter((line) => line !== "");
        if (said.length > 0) out.push(JSON.stringify(said.join(" ")));
      } else {
        const children = childrenOf(each);
        if (children.length === 0) {
          const own = text.slice(each.getStart(file), each.end);
          out.push(...(/^([{([]|(return|break|continue|debugger)\b)/.test(own) ? words(own) : [own]));
          return;
        }
        let at = each.getStart(file);
        for (const child of children) {
          const start = child.kind === K.JsxText ? child.pos : child.getStart(file);
          out.push(...words(text.slice(at, start)));
          emit(child);
          at = child.end;
        }
        out.push(...words(text.slice(at, each.end)));
      }
    };
    emit(node);
    return tidy(out);
  }

  /** A function by its name, its parameters and its body, however it is written; null for anything else. */
  functionTokens(name, node, file) {
    const type = node.type === undefined ? [] : [":", ...this.tokens(node.type, file)];
    const generic = (node.typeParameters ?? []).flatMap((each) => [...this.tokens(each, file), ","]);
    const parameters = node.parameters.flatMap((each) =>
      this.takesAdded(each) ? [] : [...this.tokens(each, file), ","],
    );
    const body =
      node.body.kind === K.Block
        ? this.tokens(node.body, file)
        : ["{", "return", ...this.tokens(unwrapped(node.body), file), ";", "}"];
    const isAsync = node.modifiers?.some((each) => each.kind === K.AsyncKeyword) ? ["async"] : [];
    const star = node.asteriskToken ? ["*"] : [];
    return tidy([
      ...isAsync,
      "function",
      ...star,
      name,
      "<",
      ...generic,
      ">",
      "(",
      ...parameters,
      ")",
      ...type,
      ...body,
    ]);
  }

  /** The units of one statement of a module or of a body that was cut up. */
  unitsOf(statement, held, place) {
    const { file } = held;
    const unit = (name, tokens, more = {}) => ({
      name,
      text: laid(tokens),
      file: held.name,
      place,
      runs: false,
      ...more,
    });
    if (statement.kind === K.ImportDeclaration) {
      if (statement.importClause !== undefined) return [];
      const from = this.source(file, statement.moduleSpecifier.text);
      return [unit(`import "${from}"`, ["import", from], { runs: true })];
    }
    // An overload's signature has no body, and is told from the others by its whole text.
    if (statement.kind === K.FunctionDeclaration && statement.body === undefined) {
      const text = laid(this.tokens(statement, file)).replace(/^export /, "");
      return [{ name: text, text, file: held.name, place, runs: false }];
    }
    if (statement.kind === K.FunctionDeclaration)
      return [unit(statement.name.text, this.functionTokens(statement.name.text, statement, file))];
    if (statement.kind === K.VariableStatement) {
      const list = statement.declarationList;
      const kind = words(file.text.slice(list.getStart(file), list.declarations[0].getStart(file)))[0];
      return list.declarations.map((each) => this.variable(each, kind, held, place));
    }
    if (TYPES.has(statement.kind)) {
      const tokens = this.tokens(statement, file);
      return [unit(statement.name.text, tokens[0] === "export" ? tokens.slice(1) : tokens)];
    }
    if (statement.kind === K.ClassDeclaration) return this.members(statement, held, place);
    const text = laid(this.tokens(statement, file));
    return [{ name: text.split("\n")[0], text, file: held.name, place, runs: true }];
  }

  variable(each, kind, held, place, value = each.initializer) {
    const { file } = held;
    const name = each.name.kind === K.Identifier ? each.name.text : laid(this.tokens(each.name, file));
    if (FUNCTIONS.has(value?.kind) && each.type === undefined && kind === "const")
      return { name, text: laid(this.functionTokens(name, value, file)), file: held.name, place, runs: false };
    const type = each.type === undefined ? [] : [":", ...this.tokens(each.type, file)];
    const made = value === undefined ? [] : ["=", ...this.tokens(value, file)];
    const text = laid(tidy([kind, name, ...type, ...made, ";"]));
    return { name, text, file: held.name, place, runs: this.reads(value), holds: true };
  }

  /** Whether a value depends on when it is taken: a literal does not, nor a name that another module gives. */
  reads(value) {
    if (value === undefined || LITERALS.has(value.kind)) return false;
    return value.kind !== K.Identifier || !(value.text === "undefined" || this.labels.get(value)?.includes("‹"));
  }

  members(statement, held, place) {
    const { file } = held;
    const owner = statement.name.text;
    const isAdded = this.added.has(owner);
    const found = [];
    const heritage = (statement.heritageClauses ?? []).flatMap((each) => this.tokens(each, file));
    if (!isAdded || heritage.length > 0)
      found.push({ name: `class ${owner}`, text: laid(heritage), file: held.name, place, runs: false });
    const isFixed = (member) => member.modifiers?.some((each) => each.kind === K.ReadonlyKeyword) ?? false;
    const given = new Set(
      (statement.members.find((each) => each.kind === K.Constructor)?.body.statements ?? []).flatMap((each) =>
        each.expression?.left?.expression?.kind === K.ThisKeyword ? [each.expression.left.name.text] : [],
      ),
    );
    const fields = new Map(
      statement.members
        .filter((each) => isAdded && each.kind === K.PropertyDeclaration)
        .filter((each) => each.initializer === undefined && given.has(each.name.text))
        .map((each) => [each.name.text, each]),
    );
    // A class makes its fields before its constructor's body runs, wherever the constructor is written.
    const isMade = (each) => each.kind === K.Constructor;
    const members = [...statement.members.filter((each) => !isMade(each)), ...statement.members.filter(isMade)];
    for (const member of members) {
      if (isAdded && member.kind === K.PropertyDeclaration) {
        if (!fields.has(member.name.text))
          found.push(this.variable(member, isFixed(member) ? "const" : "let", held, "body"));
      } else if (isAdded && member.kind === K.Constructor) {
        found.push({
          name: `${owner}.constructor`,
          text: laid(tidy(member.parameters.flatMap((each) => [...this.tokens(each, file), ","]))),
          file: held.name,
          place: "module",
          runs: false,
        });
        for (const each of member.body.statements) {
          const set = each.kind === K.ExpressionStatement ? each.expression : undefined;
          const field = set?.left?.expression?.kind === K.ThisKeyword ? fields.get(set.left.name.text) : undefined;
          // A field given its value here, as one that needs a parameter must be, is one declaration.
          if (field === undefined) found.push(...this.unitsOf(each, held, "body"));
          else found.push(this.variable(field, isFixed(field) ? "const" : "let", held, "body", set.right));
        }
      } else {
        const text = laid(this.tokens(member, file));
        const accessor = member.kind === K.GetAccessor ? "get " : member.kind === K.SetAccessor ? "set " : "";
        const isSignature = [K.MethodDeclaration, K.Constructor].includes(member.kind) && member.body === undefined;
        const name = `${owner}.${isSignature ? text : `${accessor}${member.name?.text ?? "constructor"}`}`;
        const runs = member.kind === K.PropertyDeclaration && this.reads(member.initializer);
        found.push({ name, text, file: held.name, place, runs, owner });
      }
    }
    return found;
  }

  units() {
    const all = [];
    for (const held of this.files) {
      const { file, group } = held;
      const own = [];
      for (const statement of file.statements) {
        if (!this.isCut(statement) && !this.isWrapper(statement)) {
          own.push(...this.unitsOf(statement, held, "module"));
          continue;
        }
        const name = statement.name.text;
        const { statements } = statement.body;
        const cut = this.isCut(statement);
        const head = laid(this.tokens(statement, file).slice(0, this.tokens(statement, file).indexOf("{")));
        if (cut) own.push({ name: `${name}()`, text: head, file: held.name, place: "module", runs: false });
        const place = cut ? "body" : `in ${name}`;
        for (const each of statements) own.push(...this.unitsOf(each, held, place));
      }
      all.push(...own.map((each) => ({ ...each, group })));
    }
    return all;
  }

  directives() {
    const found = new Map();
    for (const { file } of this.files)
      for (const [said] of file.text.matchAll(DIRECTIVE)) {
        const key = said.trim();
        found.set(key, (found.get(key) ?? 0) + 1);
      }
    return found;
  }
}

/** What an arrow function returns, without the parentheses round it. */
const unwrapped = (body) => (body.kind === K.ParenthesizedExpression ? body.expression : body);

/**
 * Whether a pair of parentheses is the formatter's: round JSX, or round what an arrow function returns. An object
 * keeps its own, since without them an empty one reads as an empty body.
 */
function isLaidOut(node) {
  if (node.kind !== K.ParenthesizedExpression) return false;
  if (JSX.has(node.expression.kind)) return true;
  if (node.expression.kind === K.ObjectLiteralExpression) return false;
  return node.parent.kind === K.ArrowFunction && node.expression.operatorToken?.kind !== K.CommaToken;
}

/** Tokens without what only the layout needs: a trailing comma, a union's leading bar, a last semicolon. */
function tidy(tokens) {
  const out = [];
  for (let k = 0; k < tokens.length; k += 1) {
    const [each, next, last] = [tokens[k], tokens[k + 1], out.at(-1)];
    if (each === DROPPED) {
      if (next === ",") k += 1;
      else if (last === ",") out.pop();
      continue;
    }
    if (each === "," && [")", "]", "}", ">"].includes(next) && last !== "," && last !== "[") continue;
    if (each === ";" && next === "}") continue;
    if ((each === "|" || each === "&") && ["=", "(", "<", ":", ",", "["].includes(last)) continue;
    out.push(each);
  }
  return out;
}

const laid = (tokens) => tokens.join(" ").replace(/ ; /g, " ;\n").replace(/ \{ /g, " {\n").replace(/ , /g, " ,\n");

/** The lines of `a` and `b` that differ, with two on each side, by their longest common run of lines. */
function difference(a, b) {
  const [old, now] = [a.split("\n"), b.split("\n")];
  const long = Array.from({ length: old.length + 1 }, () => new Uint32Array(now.length + 1));
  for (let i = old.length - 1; i >= 0; i -= 1)
    for (let j = now.length - 1; j >= 0; j -= 1)
      long[i][j] = old[i] === now[j] ? long[i + 1][j + 1] + 1 : Math.max(long[i + 1][j], long[i][j + 1]);
  const lines = [];
  let [i, j] = [0, 0];
  while (i < old.length || j < now.length) {
    if (i < old.length && j < now.length && old[i] === now[j]) {
      lines.push(`  ${old[i]}`);
      i += 1;
      j += 1;
    } else if (j >= now.length || (i < old.length && long[i + 1][j] >= long[i][j + 1])) lines.push(`- ${old[i++]}`);
    else lines.push(`+ ${now[j++]}`);
  }
  const near = (k) => lines.slice(Math.max(k - 2, 0), k + 3).some((line) => !line.startsWith("  "));
  return lines.filter((_, k) => near(k)).map((line) => `    ${line}`);
}

function compare(old, now, added) {
  const counts = { "the same": 0, missing: 0, different: 0, new: 0, "held twice": 0, moved: 0 };
  Object.assign(counts, { "out of order": 0, "not run": 0 });
  const report = [];
  const left = [...now];
  const matched = new Map();
  const take = (one, found) => {
    left.splice(left.indexOf(found), 1);
    matched.set(found, one);
    // What the body holds or runs would, outside every function, be one for all calls, and the reverse.
    if ((one.holds || one.runs) && (one.place === "module") !== (found.place === "module")) {
      counts.moved += 1;
      const now = found.place === "module" ? "one for every call" : "one for each call";
      report.push(`moved: ${one.name}, in ${found.file}, is now ${now} of ${CUT}`);
    } else if (one.runs && !one.holds && !one.owner && one.place === "module" && one.file !== found.file) {
      counts.moved += 1;
      report.push(`moved: ${one.name}, of ${one.file}, now runs as ${found.file} loads`);
    }
  };
  const like = (one) => left.filter((each) => each.name === one.name && each.group === one.group);
  const changed = [];
  for (const one of old) {
    const found = like(one).find((each) => each.text === one.text);
    if (found === undefined) changed.push(one);
    else {
      take(one, found);
      counts["the same"] += 1;
    }
  }
  for (const one of changed) {
    const found = like(one)[0];
    if (found === undefined) {
      counts.missing += 1;
      report.push(`missing: ${one.name}, of ${one.file}`);
      continue;
    }
    take(one, found);
    counts.different += 1;
    report.push(`different: ${one.name}, in ${found.file}`, ...difference(one.text, found.text));
  }
  for (const each of left) {
    const twice = old.some((one) => one.name === each.name && one.group === each.group);
    counts[twice ? "held twice" : "new"] += 1;
    report.push(`${twice ? "held twice" : "new"}: ${each.name}, in ${each.file}`);
    report.push(...each.text.split("\n").map((line) => `      ${line}`));
  }
  // The order in which the body's statements run: what is left of the function, with the class's fields and
  // constructor where the class is made, and a part's statements where the part is called.
  const bodies = now.filter((each) => each.place === "body");
  const isLeft = new Set(now.filter((each) => each.group === each.file && each.place === "body"));
  const rest = [...isLeft];
  const made = rest.findIndex((each) => [...added].some((name) => each.text.includes(`new @${name} (`)));
  rest.splice(Math.max(made, 0), 0, ...bodies.filter((each) => !isLeft.has(each)));
  const flow = rest.flatMap((each) => [
    ...now.filter((part) => part.place.startsWith("in ") && each.text.includes(`@${part.place.slice(3)} (`)),
    each,
  ]);
  // A file's own statements run in their order as it loads, and a class's fields as each object is made.
  const loads = Map.groupBy(
    now.filter((each) => each.place === "module"),
    (each) => `${each.file} ${each.owner ?? ""}`,
  );
  for (const run of [flow, ...loads.values()]) {
    let last = -1;
    for (const each of run) {
      const one = matched.get(each);
      if (one === undefined || !one.runs) continue;
      const at = old.indexOf(one);
      if (at < last) {
        counts["out of order"] += 1;
        report.push(`out of order: ${each.name}, in ${each.file}, now runs after ${old[last].name}`);
      } else last = at;
    }
  }
  const isRun = new Set(flow);
  for (const [each, one] of matched)
    if (one.runs && each.place !== "module" && !isRun.has(each)) {
      counts["not run"] += 1;
      report.push(`not run: ${each.name}, in ${each.file}, whose function ${CUT} does not call as it is entered`);
    }
  return { counts, report };
}

const scratch = mkdtempSync(path.join(tmpdir(), "same-tree-"));
let status = 1;
try {
  const archive = execFileSync("git", ["archive", ref, "web/src", "web/plugins", "web/tests", "web/tsconfig.json"], {
    cwd: ROOT,
    maxBuffer: 1 << 29,
  });
  execFileSync("tar", ["-x", "-C", scratch], { input: archive });
  symlinkSync(path.join(ROOT, "web/node_modules"), path.join(scratch, "web/node_modules"));
  const old = new Side(scratch, true, null);
  const before = old.units();
  const names = new Set(before.map((each) => each.name));
  if (CUT !== null && !names.has(`${CUT}()`)) throw new Error(`no function ${CUT} in ${groups.map((g) => g.old)}`);
  const twice = before.filter(
    (each, k) => !each.runs && before.findIndex((o) => o.name === each.name && o.group === each.group) < k,
  );
  if (twice.length > 0) throw new Error(`two declarations of one name: ${twice.map((each) => each.name)}`);
  const now = new Side(ROOT, false, { classes: old.classes, names });
  const { counts, report } = compare(before, now.units(), now.added);
  const [was, is] = [old.directives(), now.directives()];
  for (const said of new Set([...was.keys(), ...is.keys()]))
    if (was.get(said) !== is.get(said))
      report.push(`directive comment: ${was.get(said) ?? 0} before and ${is.get(said) ?? 0} now: ${said}`);
  if (report.length > 0) console.log(report.join("\n"));
  const said = Object.entries(counts).filter(([kind, n]) => n > 0 || kind === "the same");
  console.log(`${groups.map((g) => g.old).join(", ")}: ${said.map(([kind, n]) => `${n} ${kind}`).join(", ")}`);
  status = report.length > 0 ? 1 : 0;
} finally {
  rmSync(scratch, { recursive: true, force: true });
}
// The compiler's processes end with this one; closing them by hand prints a notice of its own.
process.exit(status);
