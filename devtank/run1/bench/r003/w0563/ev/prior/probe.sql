\set ON_ERROR_STOP 0
\set c '11111111-1111-1111-1111-111111111111'
\set c2 '22222222-2222-2222-2222-222222222222'
\set ch '33333333-3333-3333-3333-333333333333'
\set p 'decode(repeat(''aa'',32),''hex'')'
\set a 'decode(repeat(''bb'',32),''hex'')'
INSERT INTO communities(id,host) VALUES (:'c','one.test'),(:'c2','two.test');
\echo T1 person and owned agent
INSERT INTO users(community_id,pubkey,display_name) VALUES (:'c',:p,'person');
INSERT INTO users(community_id,pubkey,display_name,agent_owner_pubkey) VALUES (:'c',:a,'agent',:p);
\echo T2 private channel with person owner and agent bot
INSERT INTO channels(id,community_id,name,visibility,created_by) VALUES (:'ch',:'c','plant','private',:p);
INSERT INTO channel_members(community_id,channel_id,pubkey,role) VALUES (:'c',:'ch',:p,'owner'),(:'c',:'ch',:a,'bot');
SELECT u.display_name,m.role,(u.agent_owner_pubkey IS NOT NULL) AS is_agent FROM channel_members m JOIN users u USING(community_id,pubkey) ORDER BY 1;
\echo T3 remove agent
UPDATE channel_members SET removed_at=now(),removed_by=:p WHERE pubkey=:a;
SELECT count(*) AS active_members FROM channel_members WHERE removed_at IS NULL;
\echo T4 unknown role must fail
UPDATE channel_members SET role='superuser' WHERE pubkey=:p;
\echo T5 31-byte identity key must fail
INSERT INTO users(community_id,pubkey) VALUES (:'c',decode(repeat('cc',31),'hex'));
\echo T6 owner key absent from that community: accepted, latest schema has no foreign key (migration 0102)
INSERT INTO users(community_id,pubkey,agent_owner_pubkey) VALUES (:'c2',:a,:p);
SELECT count(*) AS orphan_agent_rows FROM users WHERE community_id=:'c2';
\echo T7 the group channel type exists in the database, people-only is enforced by relay code (groups.rs:331)
SELECT enum_range(NULL::channel_type);
