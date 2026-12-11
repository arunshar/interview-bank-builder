# Standard library only: no pytest needed for these targets.
PY := python3
D ?=

.PHONY: due log help test check review reset reset-all save save-review gates list

help:                ## list the targets
	@grep -E '^[a-z-]+:.*##' $(MAKEFILE_LIST) | sed 's/:.*## /	/'

test:                ## your exercise.py against the tests (one folder with D={{P}}001)
	$(PY) run_tests.py --target exercise $(D)

check:               ## the reference solutions against the same tests (must be green)
	$(PY) run_tests.py --target solution --summary $(D)

review:              ## the planted-bug AI candidate against the tests (D={{P}}001)
	$(PY) run_tests.py --target candidate $(D)

reset:               ## restore a blank exercise.py (D={{P}}001 is required)
	@test -n "$(D)" || (echo "usage: make reset D={{P}}001" && exit 2)
	$(PY) tools/make_exercises.py $(D)

reset-all:           ## restore every blank exercise.py
	$(PY) tools/make_exercises.py

save:                ## keep a dated copy of your attempt in attempts/ (D={{P}}001)
	@$(call save_copy,exercise.py,)

save-review:         ## keep a dated copy of your fixed ai_candidate.py in attempts/ (D={{P}}001)
	@$(call save_copy,ai_candidate.py,_ai_review)

gates:               ## solutions green, blank exercises red, every AI candidate red
	$(PY) tools/check_gates.py

list:                ## the question index, without the approach column
	@awk -F'|' 'NF > 6 { printf "|"; for (i = 2; i <= 5; i++) printf "%s|", $$i; print ""; next } { print }' INDEX.md

# $(1) is the file to copy and $(2) is a suffix for the saved name.
define save_copy
test -n "$(D)" || { echo "usage: make $@ D={{P}}001"; exit 2; }; \
f=$$(ls -d coding/$(D)*/ 2>/dev/null | head -1); \
test -n "$$f" || { echo "no coding folder starts with $(D)"; exit 2; }; \
n=$$(basename "$$f"); \
test -e "$${f}$(1)" || { echo "$$n has no $(1)"; exit 2; }; \
mkdir -p attempts; \
out="attempts/$${n}$(2)_$$(date +%Y-%m-%d_%H%M%S).py"; \
cp "$${f}$(1)" "$$out" && echo "saved $$out"
endef

due:                 ## the questions due today, most urgent first
	$(PY) tools/practice_log.py due

log:                 ## record an attempt (D={{P}}001 RESULT=pass|slow|fail MIN=22)
	@test -n "$(D)" -a -n "$(RESULT)" -a -n "$(MIN)" || (echo "usage: make log D={{P}}001 RESULT=pass MIN=22" && exit 2)
	$(PY) tools/practice_log.py log $(D) $(RESULT) $(MIN)
