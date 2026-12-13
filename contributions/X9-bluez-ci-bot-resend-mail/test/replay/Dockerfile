# The replay environment: the BlueZ CI bot, whole and unmodified, against stand-ins for GitHub, Patchwork and the mail
# server, with no network at run time.
#
# BASE is the bot's own image, built from its own Dockerfile at the revision under test:
#   docker build -t bluez-action-ci:c7d077f185cd \
#       https://github.com/bluez/action-ci.git#c7d077f185cd8916c908b45100792d80e9c8541e
# (that Dockerfile starts from ghcr.io/pv/bluez-ci-image:latest, which upstream does not pin).
#
# Build, from contributions/X9-bluez-ci-bot-resend-mail/:
#   docker build -t x9-replay -f test/replay/Dockerfile .
# The build needs the network once, to clone the bot. Running does not: see run.sh.
ARG BASE=bluez-action-ci:c7d077f185cd
FROM ${BASE}

ARG ACTION_CI_REV=c7d077f185cd8916c908b45100792d80e9c8541e
COPY patches/ /patches/
COPY patches-sync/ /patches-sync/
COPY test/replay/naive-two-line-fix-not-proposed.patch /naive.patch

# Six copies of the bot, laid out as its own Dockerfile lays them out in /:
#   original = ACTION_CI_REV
#   commit1  = + the first patch of pull request A (the decision)
#   fixed    = + all of pull request A (patches/: the decision, the mail, its tests)
#   both     = + pull request A, then pull request B (patches-sync/: the sync with no new series)
#   sync     = + pull request B alone
#   naive    = + the two-line fix of the sync without B's checks of the answer: a control, not a proposal
# The unit tests of each pull request must pass where its patches are.
RUN set -eu; \
    git clone -q https://github.com/bluez/action-ci.git /bots/src; \
    cd /bots/src; \
    git checkout -q "$ACTION_CI_REV"; \
    git config user.name replay; git config user.email replay@example.org; \
    lay() { \
        mkdir -p "/bots/$1/libs" "/bots/$1/ci" "/bots/$1/scripts"; \
        cp ./*.sh ./*.py config.json gitlint "/bots/$1/"; \
        cp libs/*.py "/bots/$1/libs/"; cp ci/*.py "/bots/$1/ci/"; cp scripts/*.sh "/bots/$1/scripts/"; \
        git rev-parse HEAD > "/bots/$1.rev"; \
    }; \
    unit() { python3 -m unittest discover -s tests 2>&1 | tail -n 1 | grep -x OK; }; \
    lay original; \
    git am -q /patches/0001-*.patch; lay commit1; \
    git am -q /patches/0002-*.patch /patches/0003-*.patch; lay fixed; unit; \
    git am -q /patches-sync/*.patch; lay both; unit; \
    git checkout -q "$ACTION_CI_REV"; git am -q /patches-sync/*.patch; lay sync; unit; \
    git checkout -q "$ACTION_CI_REV"; git apply /naive.patch; lay naive; git checkout -q .; \
    for f in cleanup_pr.py sync_patchwork.py entrypoint.sh config.json; do cmp "/bots/original/$f" "/$f"; done

# One certificate for the three stand-ins. The bot verifies it like any other (REQUESTS_CA_BUNDLE).
RUN mkdir /certs && openssl req -x509 -newkey rsa:2048 -nodes -days 3650 -subj /CN=replay \
        -addext "subjectAltName=DNS:api.github.com,DNS:patchwork.kernel.org,DNS:smtp.gmail.com" \
        -keyout /certs/world.key -out /certs/world.crt 2>/dev/null

COPY test/replay/ /replay/
ENTRYPOINT []
