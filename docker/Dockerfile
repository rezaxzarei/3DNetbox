# Dockerized NetBox 4.7.7 + 3DNetbox plugin development/integration image (ADR-007)
FROM netboxcommunity/netbox:v4.7.7

USER root
COPY pyproject.toml README.md LICENSE LICENSE-CC0 /opt/netbox_3dnetbox/
COPY netbox_3dnetbox /opt/netbox_3dnetbox/netbox_3dnetbox

RUN /usr/local/bin/uv pip install --python /opt/netbox/venv/bin/python --no-cache --no-deps -e /opt/netbox_3dnetbox \
    && DEBUG="true" SECRET_KEY="dummyKeyWithMinimumLength-------------------------" \
       /opt/netbox/venv/bin/python /opt/netbox/netbox/manage.py collectstatic --no-input

USER unit:root
