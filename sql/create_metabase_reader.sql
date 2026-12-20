-- Read-only database user for Metabase.
-- Run from the project root in PowerShell, after dbt has created the dbt_dev schema:
--   $pw = (Select-String -Path .env -Pattern "^METABASE_READER_PASSWORD=").Line.Split("=",2)[1]
--   Get-Content sql\create_metabase_reader.sql | docker compose exec -T postgres psql -U pipeline_user -d stock_market -v "reader_password=$pw"

SELECT format('CREATE ROLE metabase_reader LOGIN PASSWORD %L', :'reader_password')
WHERE NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'metabase_reader')
\gexec

ALTER ROLE metabase_reader PASSWORD :'reader_password';
GRANT CONNECT ON DATABASE stock_market TO metabase_reader;
GRANT USAGE ON SCHEMA dbt_dev TO metabase_reader;
GRANT SELECT ON ALL TABLES IN SCHEMA dbt_dev TO metabase_reader;
ALTER DEFAULT PRIVILEGES IN SCHEMA dbt_dev GRANT SELECT ON TABLES TO metabase_reader;