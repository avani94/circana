-- Circana Supabase / Postgres schema
-- Row-Level Security (RLS) enabled on every table; users may only access their own rows.

create extension if not exists "uuid-ossp";

create table if not exists users (
  id uuid primary key default uuid_generate_v4(),
  email text unique not null,
  password_hash text not null,
  avg_cycle_length int default 28,
  timezone text default 'UTC',
  created_at timestamptz default now()
);

create table if not exists cycles (
  id uuid primary key default uuid_generate_v4(),
  user_id uuid references users(id) on delete cascade,
  start_date date not null,
  end_date date,
  phase text check (phase in ('menstrual','follicular','ovulation','luteal')),
  cycle_length int,
  created_at timestamptz default now()
);

create table if not exists logs (
  id uuid primary key default uuid_generate_v4(),
  user_id uuid references users(id) on delete cascade,
  logged_at timestamptz default now(),
  log_type text check (log_type in ('text','voice','photo')),
  content jsonb not null,
  source text,
  cycle_day int,
  phase text
);

create table if not exists lab_results (
  id uuid primary key default uuid_generate_v4(),
  user_id uuid references users(id) on delete cascade,
  test_date date not null,
  source text check (source in ('pdf','photo','manual')),
  raw_text text,
  biomarkers jsonb,
  cycle_day int,
  created_at timestamptz default now()
);

create table if not exists biomarker_history (
  id uuid primary key default uuid_generate_v4(),
  user_id uuid references users(id) on delete cascade,
  lab_result_id uuid references lab_results(id) on delete cascade,
  biomarker_name text not null,
  value numeric,
  unit text,
  flag text,
  cycle_day int,
  created_at timestamptz default now()
);

create table if not exists conversations (
  id uuid primary key default uuid_generate_v4(),
  user_id uuid references users(id) on delete cascade,
  messages jsonb[] default '{}',
  context_snapshot jsonb,
  created_at timestamptz default now()
);

create table if not exists predictions (
  id uuid primary key default uuid_generate_v4(),
  user_id uuid references users(id) on delete cascade,
  prediction_type text check (prediction_type in ('period','low_energy','pms_cluster','irregular_cycle')),
  predicted_date date,
  confidence numeric,
  was_accurate boolean,
  created_at timestamptz default now()
);

create table if not exists menopause_assessments (
  id uuid primary key default uuid_generate_v4(),
  user_id uuid references users(id) on delete cascade,
  stage text check (stage in ('premenopause','early_peri','late_peri','menopause','postmenopause')),
  estimated_year_low int,
  estimated_year_high int,
  stage_confidence numeric,
  key_signals jsonb,
  created_at timestamptz default now()
);

create table if not exists insights (
  id uuid primary key default uuid_generate_v4(),
  user_id uuid references users(id) on delete cascade,
  insight_type text,
  title text,
  body text,
  data_points jsonb,
  dismissed boolean default false,
  created_at timestamptz default now()
);

alter table users enable row level security;
alter table cycles enable row level security;
alter table logs enable row level security;
alter table lab_results enable row level security;
alter table biomarker_history enable row level security;
alter table conversations enable row level security;
alter table predictions enable row level security;
alter table menopause_assessments enable row level security;
alter table insights enable row level security;

create policy "own rows only - cycles" on cycles for all using (auth.uid() = user_id);
create policy "own rows only - logs" on logs for all using (auth.uid() = user_id);
create policy "own rows only - lab_results" on lab_results for all using (auth.uid() = user_id);
create policy "own rows only - biomarker_history" on biomarker_history for all using (auth.uid() = user_id);
create policy "own rows only - conversations" on conversations for all using (auth.uid() = user_id);
create policy "own rows only - predictions" on predictions for all using (auth.uid() = user_id);
create policy "own rows only - menopause_assessments" on menopause_assessments for all using (auth.uid() = user_id);
create policy "own rows only - insights" on insights for all using (auth.uid() = user_id);
