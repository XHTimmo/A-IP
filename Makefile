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

ifneq ($(filter reference-chain reference-chain-pex,$(MAKECMDGOALS)),)
-include ics55_ecos_bgr/local.mk
NGSPICE ?= ngspice
endif

.PHONY: reference-chain reference-chain-pex
reference-chain reference-chain-pex: check
	@test -f "$(MODEL)" || { echo '请配置 ics55_ecos_bgr/local.mk 的 MODEL'; exit 1; }
	MODEL="$(MODEL)" NGSPICE="$(NGSPICE)" PYTHONPATH="$(CURDIR)/ics55_ecos_bgr:$(CURDIR)/ics55_ecos_analoglib:$(PYTHONPATH)" python3 tools/reference_chain.py $(if $(filter reference-chain-pex,$@),--pex)
