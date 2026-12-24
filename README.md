# Coke Oven Department — Cloud Maintenance Logbook

This package is prepared for public URL hosting with Streamlit Community Cloud and a shared Supabase PostgreSQL database.

## Application features
- Home, Entry, View Records pages
- Direct typing for Area, Machine Name, Equipment ID
- Date-wise, machine-wise, area-wise filters
- Keyword and status search
- Edit saved records
- Export filtered records as CSV (opens in Excel)
- No app login

## Before deployment
You will need accounts on:
- GitHub (to store the app repository)
- Supabase (online database)
- Streamlit Community Cloud (website hosting)

These accounts are separate; you do not need to install Python or Streamlit on phones/laptops that only use the deployed website.

## Deployment overview
1. Create a Supabase project.
2. In Supabase, open SQL Editor and run the contents of `supabase_schema.sql`.
3. In Supabase project settings, locate the PostgreSQL connection string (URI). Use the connection string for the server-side app; protect it as a secret. If Supabase provides a pooler connection URI, use the recommended URI for your region/project and deployment.
4. Create a GitHub repository and upload `app.py`, `requirements.txt`, and optionally `supabase_schema.sql` (do not upload the database password).
5. In Streamlit Community Cloud, deploy the repository with `app.py` as the main file.
6. In Streamlit app settings → Secrets, add:

   ```toml
   DATABASE_URL = "postgresql://postgres:<YOUR_PASSWORD>@<YOUR_HOST>:5432/postgres"
   ```

   Replace with your actual Supabase connection string. Do not paste the password into public files or this chat.
7. Deploy. Streamlit provides a URL to share.

## Security note — important
No login means anyone who has the URL may be able to view, add, and edit records. This cloud-ready version connects with a server-side database credential. Keep that credential only in Streamlit Secrets, never in the repository or browser code. Public access to a plant maintenance logbook may be inappropriate; obtain department/IT approval before publishing. For safer usage, deploy behind approved access controls or a plant network/VPN.

## Local run (optional)
Install Python 3.10+ and run:
```bash
python -m pip install -r requirements.txt
streamlit run app.py
```
Without `DATABASE_URL`, the app stores records in local `maintenance_logbook.db`. Local data and hosted Supabase data are separate.
