-- Run these read-only queries individually in an SQLite client.
-- Balanced rankings in the nine-, twelve- and nineteen-city editions.
-- For v2026.12.28, skip to the original study below.

SELECT * FROM atlas_city_summary ORDER BY city;

-- Choose from the two-week list. Change two_week_pick to four_week_pick for a longer trip.
SELECT city_rank, place, local_name, category, district, desirability,
       priority_reason, why_go, visit_tip, included_stops, admission, visit_id
FROM atlas_list WHERE city='Shanghai' AND two_week_pick=1
ORDER BY city_rank;

-- An editorial-only workshop. The host museum's ratings stay separate.
SELECT city_rank, place, admission, rating_platforms, independent_pairs
FROM atlas_list WHERE visit_id='tw-w126761';

SELECT grade, origin_family, assessment, in_valid_pair, url
FROM atlas_evidence WHERE case_id='tw-w126761' ORDER BY position;

-- For the Bund, inspect the underlying ratings and recommendations separately.
SELECT source, stars, "count", access_date, listing_url
FROM atlas_reviews WHERE visit_id='sh-c75611' ORDER BY "count" DESC;

SELECT origin_family, grade, assessment, url
FROM atlas_evidence WHERE case_id='sh-c75611' AND in_valid_pair=1
ORDER BY position;

-- Serious contenders from an earlier list, including places folded into a larger visit.
SELECT city, category, place, evidence_route, selection_reason, now_included_in
FROM atlas_selection_review
WHERE city='Kyoto' AND action='Removed' AND evidence_route='Both'
ORDER BY previous_display_rank;

-- The next examples use the twelve- or nineteen-city database.
-- Compare the independently collected evidence and the final decisions.
SELECT city, districts, public_records, city_reference, registered_documents,
       publisher_families, nominations, evaluated_cases, limitations
FROM atlas_city_research ORDER BY city;

-- Which editorial choices have no comparable public sample?
SELECT city, place, category, city_rank, independent_pairs, visit_id
FROM atlas_list
WHERE city IN (SELECT city FROM atlas_city_research)
  AND admission='Editorial' AND rating_platforms=0
ORDER BY city, city_rank;

-- Follow a late addition and a reconsideration. Ranks are null outside the list.
SELECT place, first_outcome, before_reserved, final_outcome,
       initial_rank, before_reserved_rank, final_rank, evidence_change
FROM atlas_challenge WHERE final_rank IS NOT NULL AND initial_rank IS NULL;

-- Dapsimni qualified on two independent recommendations despite a small sample.
SELECT grade, origin_family, author, vintage, in_valid_pair, assessment, url
FROM atlas_evidence WHERE case_id='se-dapsimni' ORDER BY position;

-- A well-known restaurant on the watchlist. Separate the kitchen from neighbors.
SELECT d.place, d.action, d.reason, a.public_triggers_veto, a.change_trigger
FROM atlas_decisions d JOIN atlas_assessments a USING(case_id)
WHERE case_id='bk-jayfai';

SELECT counted, listing_name, source, stars, "count", rounded, scope_note, listing_url
FROM atlas_case_reviews WHERE case_id='bk-jayfai' ORDER BY counted DESC, "count" DESC;

-- Why keep one branch of a successful restaurant chain?
SELECT d.place, d.action, a.lead_count, a.lead_stars, a.admission, d.reason
FROM atlas_decisions d JOIN atlas_assessments a USING(case_id)
WHERE d.city='Guangzhou' AND d.place LIKE 'Dian Dou De%' ORDER BY d.selected DESC;

-- Look for thin district coverage. Counts of provisional groups may include duplicates.
SELECT district, category, public_groups, initial_rating_flags, located_decisions, visits
FROM atlas_district_coverage WHERE city='Guangzhou' AND category='Shops'
ORDER BY public_groups;

-- A trial changes one input at a time. Each of these visits loses all eligibility
-- when a particular platform's displayed score falls by a tenth of a star.
SELECT city, place, admission, visit_id
FROM atlas_source_quality WHERE fragile_to_01=1 AND desirability='Essential';

-- The following examples use the nineteen-city database.
-- New decision or reconsideration after opening the reserved sources?
SELECT city, place, category,
       CASE WHEN nullif(before_reserved,'') IS NULL THEN 'New decision'
            ELSE 'Reconsidered' END AS change, final_route, final_rank
FROM atlas_challenge
WHERE city IN (SELECT city FROM atlas_city_research WHERE study_date='2026-12-30')
  AND final_rank IS NOT NULL AND before_reserved_rank IS NULL
ORDER BY city, final_rank;

-- See how one exact-address listing changed a Rome decision.
SELECT first_outcome, before_reserved, final_outcome, initial_rank, final_rank
FROM atlas_challenge WHERE case_id='rm-freni';
SELECT source, listing_name, stars, "count", counted, scope_note, listing_url
FROM atlas_case_reviews WHERE case_id='rm-freni' ORDER BY counted DESC, "count" DESC;

-- Find recommendations blocked by a contradictory public sample.
SELECT d.city, d.place, d.action, d.reason, a.change_trigger
FROM atlas_decisions d JOIN atlas_assessments a USING(case_id)
WHERE a.raw_pair_pass AND a.public_triggers_veto
  AND d.city IN (SELECT city FROM atlas_city_research WHERE study_date='2026-12-30')
ORDER BY d.city, d.place;

-- Examine all of London's boroughs, including those with no independent pin.
SELECT district, SUM(public_groups) AS provisional_groups, SUM(visits) AS places,
       SUM(two_weeks) AS two_week_picks
FROM atlas_district_coverage WHERE city='London'
GROUP BY district ORDER BY places, district;

-- Original public review study, preserved in every edition.
-- The ranks and guide counts below describe the December 28 edition.
-- 1. Review city coverage without counting supporting references as guides.
SELECT * FROM city_summary ORDER BY city;

-- 2. Get every selected Shanghai area with its published rank.
SELECT city_rank, place, local_name, district, lead_stars, lead_count,
       guide_matches, why_go, latitude, longitude
FROM places
WHERE city='Shanghai' AND category='Areas'
ORDER BY city_rank;

-- 3. Show the evidence behind The Bund. Read listings and articles
-- separately so three listings and 31 guide links do not become 93 votes.
SELECT source, listing_name, stars, "count" AS reviews, listing_url
FROM place_listings WHERE atlas_id='sh-c75611' ORDER BY source;

SELECT publisher, title, route, url
FROM place_guides WHERE atlas_id='sh-c75611' ORDER BY publisher, title;

-- 4. Which ranked places have no direct guide match in this study?
SELECT city, city_rank, place, lead_stars, lead_count, lead_source, lead_url
FROM places WHERE guide_matches=0 ORDER BY city, city_rank;

-- 5. Trace a screened candidate through assessment, including exclusions.
SELECT candidate_id, place, local_name, category, outcome, basis, explanation
FROM candidates WHERE city='Kyoto' AND outcome<>'Selected'
ORDER BY lead_count DESC, candidate_id LIMIT 20;

-- 6. Examine individual guide mentions and their recorded name matches.
SELECT m.mention_id, g.title, m.source_name, m.match_status,
       m.candidate_id, m.atlas_id, g.url
FROM mentions AS m JOIN guides AS g USING(guide_id)
WHERE m.guide_id='sh-G025' ORDER BY m.mention_id;

-- 7. Review original observations. Repeated copies across rounds are possible.
SELECT path, observed, url, json_extract(payload,'$.title') AS source_title
FROM raw_observations WHERE path LIKE 'atlas3/raw/%'
ORDER BY path LIMIT 20;

-- 8. Follow the stored record ID even when it referred to a listing.
SELECT s.search_idea, x.recorded_id, x.reported_outcome, x.candidate_id,
       x.via_listing, c.outcome, c.explanation
FROM lead_links x JOIN search_leads s USING(lead_id)
LEFT JOIN candidates c USING(candidate_id)
WHERE x.lead_id='kyL191';

-- 9. Read a supporting audit table as JSON. Use datasets to find other names.
SELECT json_extract(fields,'$.place') AS place,
       json_extract(fields,'$.decision_after_comparison') AS decision,
       json_extract(fields,'$.reason_for_membership_change') AS reason
FROM study_rows WHERE file='Checks/Review-stages.csv'
AND json_extract(fields,'$.city')='Shanghai'
ORDER BY row_number LIMIT 10;

-- 10. The follow-up is a separate study. These rows never add to city ranks.
SELECT case_number, name, why_visit, rationale
FROM second_look ORDER BY case_number;
