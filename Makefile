.PHONY: doctor verify-phase

doctor:
	python3 -m scripts.verify_phase1a --doctor

verify-phase:
ifeq ($(PHASE),0)
	python3 scripts/verify_phase0.py
else ifeq ($(PHASE),1A)
	python3 -m scripts.verify_phase1a
else
	$(error Supported phases are 0 and 1A. Set PHASE explicitly)
endif
