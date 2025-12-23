# Security Policy

## Reporting a Vulnerability

**Please do NOT open a public issue for security vulnerabilities.**

Instead, please email security@example.com with:

1. Description of the vulnerability
2. Steps to reproduce (if applicable)
3. Potential impact
4. Suggested fix (optional)

We will acknowledge receipt within 48 hours and provide status updates.

## Security Best Practices

### Environment Variables
- Never commit `.env` files
- Use strong, unique values for secrets
- Rotate API keys regularly
- Use separate keys for development and production

### Database
- Always use HTTPS for connections
- Enable SSL/TLS for PostgreSQL
- Use strong passwords
- Implement proper backups

### API Security
- Validate all input data
- Use rate limiting
- Implement CORS properly
- Add authentication for sensitive endpoints
- Use HTTPS in production

### Dependencies
- Keep dependencies up to date
- Monitor security advisories
- Run `pip audit` regularly
- Check `poetry audit` or equivalent

### Deployment
- Use environment-specific configurations
- Don't expose debug mode in production
- Enable logging for security events
- Use proper firewall rules
- Implement DDoS protection

## Security Headers

Production deployment should include:

```
Strict-Transport-Security: max-age=31536000; includeSubDomains
X-Content-Type-Options: nosniff
X-Frame-Options: DENY
X-XSS-Protection: 1; mode=block
Content-Security-Policy: default-src 'self'
```

## Third-party Dependencies

We monitor security vulnerabilities in dependencies using:
- Dependabot
- pip-audit
- GitHub Security Advisories

## Compliance

- OWASP Top 10 guidelines
- GDPR compliance for user data
- Data protection regulations

## Security Updates

Security patches are released as part of:
- Patch versions (X.Y.Z) for critical issues
- Minor versions (X.Y) for important updates
- Major versions (X) for breaking security changes

## Contact

Security Team: security@example.com
GPG Key: [if applicable]
