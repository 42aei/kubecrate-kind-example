.RECIPEPREFIX := >

.PHONY: local-check local-up local-status local-restart local-recreate local-down validate validate-kind-consumer

local-check:
> ./scripts/local-demo.sh check

local-up:
> ./scripts/local-demo.sh up

local-status:
> ./scripts/local-demo.sh status

local-restart:
> ./scripts/local-demo.sh restart

local-recreate:
> ./scripts/local-demo.sh recreate

local-down:
> ./scripts/local-demo.sh down

validate: validate-kind-consumer

validate-kind-consumer:
> python3 tests/validate-kind-consumer.py
