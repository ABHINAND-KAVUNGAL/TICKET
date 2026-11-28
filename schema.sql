begin;
create table public.ticket_profiles(id uuid primary key references auth.users on delete cascade, role text not null default 'customer' check(role in ('customer','agent','admin')));
create function public.ticket_new_profile() returns trigger language plpgsql security definer set search_path=public as $$ begin insert into ticket_profiles(id) values(new.id); return new; end; $$;
create trigger ticket_new_profile after insert on auth.users for each row execute function public.ticket_new_profile();
insert into public.ticket_profiles(id) select id from auth.users on conflict do nothing;
create function public.ticket_staff() returns boolean language sql stable security definer set search_path=public as $$ select exists(select 1 from ticket_profiles where id=auth.uid() and role in ('agent','admin')); $$;
create table public.ticket_tickets(id bigint generated always as identity primary key, customer uuid not null references ticket_profiles, subject text not null check(length(subject) between 1 and 160), description text not null check(length(description) between 1 and 5000), priority text not null check(priority in ('Low','Medium','High','Critical')), status text not null default 'Open' check(status in ('Open','In Progress','Pending','Resolved','Closed')), created_at timestamptz not null default now());
create table public.ticket_messages(id bigint generated always as identity primary key,ticket_id bigint not null references ticket_tickets on delete cascade,author uuid not null references ticket_profiles,body text not null check(length(body) between 1 and 5000),internal boolean not null default false,created_at timestamptz not null default now());
alter table ticket_profiles enable row level security; alter table ticket_tickets enable row level security; alter table ticket_messages enable row level security;
create policy profile_read on ticket_profiles for select to authenticated using(id=auth.uid());
create policy ticket_read on ticket_tickets for select to authenticated using(customer=auth.uid() or ticket_staff());
create policy ticket_create on ticket_tickets for insert to authenticated with check(customer=auth.uid() and status='Open');
create policy ticket_update on ticket_tickets for update to authenticated using(ticket_staff()) with check(ticket_staff());
create policy message_read on ticket_messages for select to authenticated using((not internal or ticket_staff()) and exists(select 1 from ticket_tickets where id=ticket_id));
create policy message_create on ticket_messages for insert to authenticated with check(author=auth.uid() and (not internal or ticket_staff()) and exists(select 1 from ticket_tickets where id=ticket_id));
revoke all on ticket_profiles,ticket_tickets,ticket_messages from anon,authenticated;
grant select on ticket_profiles to authenticated; grant select,insert on ticket_tickets,ticket_messages to authenticated; grant update(status) on ticket_tickets to authenticated; grant usage,select on sequence public.ticket_tickets_id_seq, public.ticket_messages_id_seq to authenticated;

commit;
