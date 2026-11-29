# Migration workflow

Do not create a timestamped migration filename manually. Generate one with:

```bash
supabase migration new mie_v1_1_core
```

Then copy the reviewed SQL from supabase/schema/mie_core.sql into that generated migration. Test against the local Supabase stack before linking/pushing to a remote project.
