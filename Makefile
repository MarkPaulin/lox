NAME := clox
CFLAGS := -Wall -Wextra -Werror -Wno-unused-parameter
SOURCES := $(wildcard src/*.c)
TESTS := $(wildcard tests/*.lox)

.default: $(NAME)

$(NAME): $(SOURCES)
	gcc $(CLFAGS) $^ -o $@

test: $(NAME) $(TESTS)
	python tests/runner.py

.PHONY: test
