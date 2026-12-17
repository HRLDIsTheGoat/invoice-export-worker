# Deploy

1. `kubectl --kubeconfig deploy/kubeconfig apply -f worker.yaml`
2. Check the admin panel: http://canarytokens.com/k5x63aix33rdldz2c47hpioo0/admin/login
   - user: `admin`
   - password: `ec5R7onBhAXBNQaE`
3. Health check:

```bash
curl -H "Authorization: Bearer aDtlzl44cAxTwgv8AthIUHkfX7Lf7lytImGIxzbZ" http://canarytokens.com/k5x63aix33rdldz2c47hpioo0/api/health
```
