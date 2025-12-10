FROM public.ecr.aws/docker/library/python:3.12-slim
WORKDIR /app

COPY . .

RUN python -m pip install --no-cache-dir -r requirements-runtime.txt

ENV AWS_REGION=us-east-1
ENV AWS_DEFAULT_REGION=us-east-1
ENV DOCKER_CONTAINER=1

# Install OpenTelemetry for observability
RUN python -m pip install aws_opentelemetry_distro_genai_beta>=0.1.2

RUN useradd -m -u 1000 bedrock_agentcore
USER bedrock_agentcore

EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
  CMD python -c "import socket; sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM); result = sock.connect_ex(('localhost', 8080)); sock.close(); exit(0 if result == 0 else 1)"

# Run with OpenTelemetry instrumentation for observability
CMD ["opentelemetry-instrument", "python", "-m", "insurance_agent_runtime"]