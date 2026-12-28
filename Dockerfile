FROM python:3.11-slim
WORKDIR /app
COPY . .
ENV PYTHONPATH=/app/src
ENV PYTHONDONTWRITEBYTECODE=1
RUN python3 -m uat_defect_sla_triage.cli --help > /dev/null
ENTRYPOINT ["python3", "-m", "uat_defect_sla_triage.cli"]
CMD ["audit"]
