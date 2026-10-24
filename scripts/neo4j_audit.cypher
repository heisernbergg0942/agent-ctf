// ctf-platform Neo4j full audit. Run:
//   NEO=$(docker exec ctf-platform-neo4j-1 printenv NEO4J_AUTH)
//   docker exec -i ctf-platform-neo4j-1 cypher-shell -u "${NEO%%/*}" -p "${NEO#*/}" --format plain < scripts/neo4j_audit.cypher

// ---- inventory ---------------------------------------------------------------
MATCH (n) RETURN count(n) AS total_nodes;
MATCH ()-[r]->() RETURN count(r) AS total_relationships;
MATCH (n) UNWIND labels(n) AS l RETURN l AS label, count(*) AS nodes ORDER BY nodes DESC;
MATCH ()-[r]->() RETURN type(r) AS relationship, count(*) AS n ORDER BY n DESC;

// ---- schema ------------------------------------------------------------------
SHOW INDEXES YIELD name, type, labelsOrTypes, properties RETURN name, type, labelsOrTypes, properties;
SHOW CONSTRAINTS YIELD name, type, labelsOrTypes, properties RETURN name, type, labelsOrTypes, properties;

// ---- competing category schemas ---------------------------------------------
MATCH (k:Category) RETURN 'Category' AS kind, k.name AS name, count { (k)<-[:IN_CATEGORY]-() } AS used_by;
MATCH (k:ChallengeCategory) RETURN 'ChallengeCategory' AS kind, k.name AS name, count { (k)<-[:HAS_CHALLENGE]-() } AS used_by;

// ---- health: solved accounting ----------------------------------------------
MATCH (c:Challenge) RETURN count(c) AS total_challenges;
MATCH (c:Challenge) WHERE c.solved = true RETURN count(c) AS solved_true;
MATCH (c:Challenge) WHERE c.status = 'verified solved' RETURN count(c) AS verified_solved;
MATCH (c:Challenge) WITH c, count { (c)-[:YIELDS_FLAG]->() } AS nf WHERE nf > 1
  RETURN c.name AS multi_flag_challenge, nf AS flags ORDER BY nf DESC;
MATCH (f:Flag) WHERE f.value CONTAINS '...'
  RETURN 'placeholder flag' AS issue, f.value AS detail, count { (f)<-[:YIELDS_FLAG]-() } AS linked_to;

// ---- health: duplicates ------------------------------------------------------
MATCH (c:Challenge) WITH toLower(c.name) AS n, collect(c.name) AS names, count(*) AS k
  WHERE k > 1 RETURN n AS duplicate_name, k, names;
MATCH (c:Challenge) WHERE c.name IN ['Moving On','Normal El-Gamal','CU29','FatBoy','Secret Sum']
  RETURN c.name AS name, count(*) AS copies, collect(coalesce(c.competition,'<none>')) AS comps,
         collect(coalesce(c.source,'<none>')) AS sources;

// ---- health: scanner noise and orphans --------------------------------------
MATCH (c:Challenge) WHERE c.source = 'sandbox_scanner' RETURN count(c) AS scanner_sourced_nodes;
MATCH (c:Challenge) WHERE c.name IN ['dist','tests','testdir','challenge','chal','2','5','core_application']
  RETURN 'junk challenge node' AS issue, c.name AS detail, c.source AS src;
MATCH (c:Challenge) WHERE NOT (c)-[:YIELDS_FLAG]->(:Flag) RETURN 'no flag' AS issue, c.name AS detail;
MATCH (c:Challenge) WHERE NOT (c)-[:USES_TECHNIQUE]->(:Technique) RETURN 'no technique' AS issue, c.name AS detail;
MATCH (f:Flag) WHERE NOT ()-[:YIELDS_FLAG]->(f) RETURN 'orphan flag' AS issue, f.name AS detail;
MATCH (t:Technique) WHERE NOT ()-[:USES_TECHNIQUE]->(t) RETURN 'unused technique' AS issue, t.name AS detail;
MATCH (x:Tool) WHERE NOT ()-[:USES_TOOL]->(x) RETURN 'unused tool' AS issue, x.name AS detail;

// ---- the authoritative solved set (verified FlagYard-era records) ------------
MATCH (c:Challenge {status:'verified solved'})-[:YIELDS_FLAG]->(f:Flag)
  RETURN c.name AS challenge, c.category AS category, f.value AS flag ORDER BY challenge;
