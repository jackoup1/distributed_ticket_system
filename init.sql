create table if not exists tickets (
    id serial primary key,
    requester_name text not null,
    requester_email text not null,
    title text not null,
    description text not null,
    category text,
    priority text,
    assigned_team text,
    status text not null default 'queued',
    error_message text,
    created_at timestamp default current_timestamp,
    updated_at timestamp default current_timestamp
);