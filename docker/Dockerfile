# Dockerized NetBox 4.7.7 + 3DNetbox plugin development/integration image (ADR-007)
FROM netboxcommunity/netbox:v4.7.7

USER root
COPY pyproject.toml README.md LICENSE LICENSE-CC0 /opt/netbox_3dnetbox/
COPY netbox_3dnetbox /opt/netbox_3dnetbox/netbox_3dnetbox

RUN /opt/netbox/venv/bin/pip install --no-cache-dir --no-deps -e /opt/netbox_3dnetbox \
    && SECRET_KEY="build-only-collectstatic-key-0123456789abcdef0123456789abcdef" \
       API_TOKEN_PEPPER_1="build-only-pepper-0123456789abcdef0123456789abcdef0123456789" \
       /opt/netbox/venv/bin/python /opt/netbox/netbox/manage.py collectstatic --no-input

USER unit:root
