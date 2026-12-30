-- 1. Enable RLS on user-owned tables
alter table public.profiles enable row level security;
alter table public.user_goals enable row level security;
alter table public.meals enable row level security;
alter table public.meal_items enable row level security;
alter table public.workout_sessions enable row level security;

-- 2. Enable RLS on shared / cached tables
alter table public.exercises enable row level security;
alter table public.food_cache enable row level security;

-- 3. profiles (id matches auth.users.id)
drop policy if exists "profiles_select_own" on public.profiles;
create policy "profiles_select_own" on public.profiles
  for select using (auth.uid() = id);

drop policy if exists "profiles_insert_own" on public.profiles;
create policy "profiles_insert_own" on public.profiles
  for insert with check (auth.uid() = id);

drop policy if exists "profiles_update_own" on public.profiles;
create policy "profiles_update_own" on public.profiles
  for update using (auth.uid() = id) with check (auth.uid() = id);

-- 4. user_goals
drop policy if exists "user_goals_all_own" on public.user_goals;
create policy "user_goals_all_own" on public.user_goals
  for all using (auth.uid() = user_id) with check (auth.uid() = user_id);

-- 5. meals
drop policy if exists "meals_all_own" on public.meals;
create policy "meals_all_own" on public.meals
  for all using (auth.uid() = user_id) with check (auth.uid() = user_id);

-- 6. meal_items (casts user_id to uuid safely if it's text, or works directly if uuid)
drop policy if exists "meal_items_all_own" on public.meal_items;
create policy "meal_items_all_own" on public.meal_items
  for all using (auth.uid() = user_id::uuid) with check (auth.uid() = user_id::uuid);

-- 7. workout_sessions
drop policy if exists "workout_sessions_all_own" on public.workout_sessions;
create policy "workout_sessions_all_own" on public.workout_sessions
  for all using (auth.uid() = user_id) with check (auth.uid() = user_id);

-- 8. exercises (shared read-only library)
drop policy if exists "exercises_read_all" on public.exercises;
create policy "exercises_read_all" on public.exercises
  for select using (true);