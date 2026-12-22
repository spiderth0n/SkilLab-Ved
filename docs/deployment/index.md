---
title: Deployment
description: Deploy Ved in production environments
---

# Deployment

Ved supports multiple deployment strategies for different environments
and scales.

## Docker

The recommended way to deploy Ved in production. Multi-stage builds
with CPU and GPU (NVIDIA CUDA, AMD ROCm) variants.

[:octicons-arrow-right-24: Docker deployment](docker.md)

## systemd (Linux)

Run Ved as a managed system service on Linux servers.

[:octicons-arrow-right-24: systemd setup](systemd.md)

## launchd (macOS)

Register Ved as a launch agent on macOS.

[:octicons-arrow-right-24: launchd setup](launchd.md)

## API Server

Run Ved as an OpenAI-compatible HTTP server via `ultron serve`.

[:octicons-arrow-right-24: API server guide](api-server.md)
