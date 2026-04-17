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

create table if not exists audit_logs (
    id serial primary key,
    request_id varchar(50) not null,
    service varchar(50) not null,
    action varchar(50) not null,
    status varchar(50) not null,
    payload text,
    timestamp timestamp default current_timestamp
);