# Dockerized NetBox 4.7.7 + 3DNetbox plugin development/integration image (ADR-007)
FROM netboxcommunity/netbox:v4.7.7

USER root
COPY pyproject.toml README.md /opt/netbox_3dnetbox/
COPY netbox_3dnetbox /opt/netbox_3dnetbox/netbox_3dnetbox
COPY catalog /opt/netbox_3dnetbox/catalog

RUN /opt/netbox/venv/bin/pip install --no-cache-dir --no-deps -e /opt/netbox_3dnetbox \
    && /opt/netbox/venv/bin/python /opt/netbox/netbox/manage.py collectstatic --no-input

USER unit:root
