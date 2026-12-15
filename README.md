# lox

clox compiler from the second half of [Crafting Interpreters](https://github.com/munificent/craftinginterpreters).

## testing

There are tests and a crude test runner under `tests/`. Tests are `.lox` files which can have a few special comments:

* `// expect:` - output must match the expected lines
* `// expect exit:` - process must end with the given exit code
* `// expect error:` - error messages must match the expected lines

If no expectations are present in a file, the runner just checks the file runs and exits successfully.