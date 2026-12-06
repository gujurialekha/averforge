# Project structure

How a project's code is organised, so that every module, task and builder finds things in the same place. The architect records the decisions in the HLD, section 12 ([../templates/hld.md](../templates/hld.md)); builders get them under "Project facts" in their brief.

This reference adds no new pattern. There is no mandate for layered, hexagonal or any other folder scheme: the framework's own conventions win.

## Layout
- **Use the framework's conventional layout.** Take it from the framework's official docs or its project generator, and record which one in the HLD, with a link. Don't invent a layout.
- **An existing project keeps its layout.** Record what is there. Reorganise only when the user asks.
- **Tests go where the ecosystem puts them** (next to the code, or a `test/` or `tests/` folder). Pick one, record it, and keep to it.
- **A monorepo or polyrepo is a decision** (DEC-15, an ADR), not a layout detail.

## Modules
- **A module is a business capability** (bookings, billing, accounts), not a technical layer. Each owns its data (ARCH-03).
- **One public entry point per module.** For example `index.ts`, a package's `__init__.py`, or a Go package's exported names. Everything else in the module is private to it.
- **No deep imports into another module.** Import another module only through its public entry point. Never reach into its files, internals, private names or tables.
- **Use the language's own privacy first.** Go: code in or below an `internal` directory can be imported only by code that shares the path above it. Java and Kotlin: package-private classes. Then add a dependency-rule check for what the language can't enforce.
- **No cycles between modules.** If two modules need each other, one of them is in the wrong place, or the shared part is a third module.
- **Extract a service only for a recorded trigger** (ARCH-03): independent scaling, separate team ownership, a compliance boundary or a different runtime.

## Shared code
- **Duplicate until the third real use**, then extract (the code discipline rule).
- **An extracted module has one named purpose:** `money`, `dates`, `pagination`. Never a grab-bag `common`, `shared` or `utils` that everything imports. That couples every module to everything else (the ARCH anti-pattern).
- **Shared code depends on nothing feature-specific.** If it imports a feature module, it isn't shared.

## Cross-cutting concerns: one home each
For Standard and Enterprise work, the walking skeleton builds each concern that applies **once**, in one place. Every later task uses it and never adds a second one. Include a concern only when its trigger applies; a single-tenant app has no tenant context.

| Concern | Checklist | Applies when |
|---|---|---|
| Config loader, validated at startup | DEP-02 | always |
| Logging and telemetry setup | OBS-01, OBS-02 | always |
| Central error handler | SEC-08 | always |
| Request context: correlation ID, plus tenant when multi-tenant | SAAS-02 | a server handles requests |
| Authorisation policy point | IAM-09 | users have roles or own data |
| Data-access module | SAAS-03 | the app has a database |
| Adapters, one per integration | INT-02 | an external service is called |

- **Record each location** (a path) in the HLD, section 12.
- **What "one home" means for builders:**
  - read configuration only in the config module; everything else receives typed values from it;
  - log only through the project's logger; no `print`, `console.log` or a second logger;
  - raise or return errors in the project's error format; the central handler turns them into responses;
  - call external services only through their adapter.
- The checklist rows hold the detail (for example, what to validate and what never to log). Read them there.

## Configuration keys
- **Commit an `.env.example`** at the repository root: every key the app reads, with no real values. One comment per key: what it is for, whether it is required, and its default.
- **Keep `.env` git-ignored.** Real secrets live in a secret store (SEC-03), never in either file.
- **The config loader and `.env.example` change together.** A new key is added to both in the same change, and to the README's setup steps when a developer must set it (DOC-01).

## Dependency-rule check (ARCH-09)
Module boundaries are enforced by the project's own tool, not by the kit; the kit can't parse every language's imports.

- **When:** the project has two or more modules.
- **Rules to encode:**
  - no import of another module's internals (only its public entry point);
  - no cycles between modules;
  - layer direction, if the framework has layers.
- **Record it** in `.averforge/state.md` under "Check commands" as `- Architecture check: <command>`. `verify` re-runs it with the other check commands.
- **Write `none`** when the project has one module, or when the rules run inside the existing `Lint:` command.
- **Adding the tool is a dev dependency.** It goes in the plan as its own task, like any other dependency, and the user approves it.
- **Start with the rules the code already obeys,** so the check passes on day one. Tighten it in later tasks.

### Examples by ecosystem
Check the tool's current docs before configuring it; options change between major versions.

| Ecosystem | Tool | Config | Architecture check |
|---|---|---|---|
| JavaScript, TypeScript | dependency-cruiser | `.dependency-cruiser.js` (created by `npx dependency-cruiser --init`) | `npx dependency-cruiser --config .dependency-cruiser.js src` |
| JavaScript, TypeScript | eslint-plugin-boundaries | ESLint config: `boundaries/elements` setting, `boundaries/dependencies` rule | `none` (the `Lint:` command runs it) |
| Python | import-linter | `.importlinter`, `setup.cfg`, or `[tool.importlinter]` in `pyproject.toml` | `lint-imports` |
| Java, Kotlin | ArchUnit (`com.tngtech.archunit:archunit-junit5`) | a test class, for example `ArchitectureTest` | the build's test command for that class, for example `./gradlew test --tests '*ArchitectureTest'` |
| Go | `internal` directories, plus depguard in golangci-lint | `.golangci.yml` | `golangci-lint run` |

**dependency-cruiser:** one `forbidden` rule per module, so nothing outside `src/billing/` imports past its entry point:
```js
{ name: "billing-public-entry-only", severity: "error",
  from: { pathNot: "^src/billing/" },
  to: { path: "^src/billing/", pathNot: "^src/billing/index\\.ts$" } }
```

**eslint-plugin-boundaries:** define each module as an element under `boundaries/elements` and restrict imports with the `boundaries/dependencies` rule. The older `element-types`, `entry-point` and `no-private` rules are deprecated in favour of it.

**import-linter:** contract types include `forbidden`, `layers` and `independence`. `independence` keeps modules from importing each other at all:
```ini
[importlinter]
root_package = myproject

[importlinter:contract:modules]
name = Feature modules are independent
type = independence
modules =
    myproject.bookings
    myproject.billing
```
Use `forbidden` instead when one module may use another only through a named public module.

**ArchUnit:** rules are ordinary tests, so the test run enforces them:
```java
@AnalyzeClasses(packages = "com.example.myapp")
class ArchitectureTest {
  @ArchTest
  static final ArchRule noCycles =
      SlicesRuleDefinition.slices().matching("..myapp.(*)..").should().beFreeOfCycles();
}
```
For one-way rules use `noClasses().that().resideInAPackage("..billing..").should().dependOnClassesThat().resideInAPackage("..bookings.internal..")`.

**Go:** put each module's private code in `<module>/internal/`; the Go toolchain refuses imports of it from outside. Use depguard (`linters.settings.depguard.rules`, with `deny` entries of `pkg` and `desc`) only for rules `internal` can't express, such as banning a package.

**Other ecosystems:** use the ecosystem's own dependency-rule tool if there is one. If there isn't, rely on the language's privacy and on review, and write `Architecture check: none`.
