NAME := clox
CFLAGS := -Wall -Wextra -Werror -Wno-unused-parameter
SOURCES := $(wildcard *.c)

$(NAME): $(SOURCES)
	gcc $(CLFAGS) $^ -o $@
