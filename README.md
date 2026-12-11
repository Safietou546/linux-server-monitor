
# Linux Server Monitor & Security Checker

A Python-based project for monitoring basic Linux system resources and checking selected system security settings.

## Features

### System Monitoring
- CPU usage monitoring
- RAM usage monitoring
- Disk usage monitoring
- Configurable warning thresholds

### Service Monitoring
- Checks whether SSH and Cron services are running
- Logs service statuses

### Security Checks
- Displays listening TCP and UDP ports
- Checks whether SSH root login is disabled
- Logs monitoring and security results

## Technologies
- Python 3
- Ubuntu Server
- Linux
- systemctl
- journalctl
- Git

## Requirements
- Ubuntu/Linux
- Python 3
- OpenSSH server
- `ss` command

## Run the project

From the project root directory:

```bash
python3 src/monitor.py
```

## Project Status

This is a personal learning project developed to learn more about Python, Linux system administration, monitoring and basic security checks.

The security checks are basic checks and do not replace a professional security audit.
