IPS := $(shell git config -f .gitmodules --get-regexp '^submodule\..*\.path$$' | cut -d' ' -f2)

.PHONY: list init check test
list:
	@git submodule status

init:
	git submodule update --init --recursive

check:
	@test -n "$(IPS)" || { echo '没有注册 IP'; exit 1; }
	@set -e; for ip in $(IPS); do \
		test -e "$$ip/.git" && test -f "$$ip/Makefile" && \
		test "$$(git rev-parse ":$$ip")" = "$$(git -C "$$ip" rev-parse HEAD)" || \
		{ echo "$$ip 未初始化、缺少 Makefile 或版本与主仓库索引不一致"; exit 1; }; \
		echo "$$ip $$(git -C "$$ip" rev-parse --short HEAD)"; \
		git -C "$$ip" status --short; \
	done

test: check
	@set -e; for ip in $(IPS); do $(MAKE) -C "$$ip" test; done
