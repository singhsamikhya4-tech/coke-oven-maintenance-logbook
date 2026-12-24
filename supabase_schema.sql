-- Supabase SQL Editor: run this schema to create the shared maintenance logbook table.
CREATE TABLE IF NOT EXISTS public.maintenance_records (
    id BIGSERIAL PRIMARY KEY,
    work_date TEXT NOT NULL,
    area TEXT NOT NULL,
    machine_name TEXT NOT NULL,
    equipment_id TEXT,
    maintenance_type TEXT,
    problem_observed TEXT,
    work_done TEXT NOT NULL,
    spare_parts_used TEXT,
    status TEXT NOT NULL DEFAULT 'Completed',
    technician_name TEXT,
    remarks TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_work_date ON public.maintenance_records(work_date);
CREATE INDEX IF NOT EXISTS idx_machine_name ON public.maintenance_records(machine_name);
CREATE INDEX IF NOT EXISTS idx_area ON public.maintenance_records(area);

-- Note: this app connects with a database connection string (server-side secret).
-- Do not expose the database password or connection string in a public repository.
