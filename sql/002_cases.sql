CREATE TABLE IF NOT EXISTS investigation_cases (
    source_id text PRIMARY KEY REFERENCES transactions(source_id),
    status text NOT NULL DEFAULT 'open' CHECK (status IN ('open','in_review','closed')),
    decision text NOT NULL DEFAULT 'unresolved' CHECK (decision IN ('unresolved','fraud','legitimate')),
    version integer NOT NULL DEFAULT 1,
    updated_at timestamptz NOT NULL DEFAULT now(),
    CHECK ((status = 'closed') = (decision <> 'unresolved'))
);
CREATE TABLE IF NOT EXISTS case_events (
    event_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    source_id text NOT NULL REFERENCES investigation_cases(source_id),
    version integer NOT NULL,
    status text NOT NULL,
    decision text NOT NULL,
    reason text NOT NULL,
    actor text NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE(source_id,version)
);
