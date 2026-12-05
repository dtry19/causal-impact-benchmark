-- The same NSW treated participants appear in both comparison designs.
-- Always group by sample; never pool these rows as distinct people.
DROP VIEW IF EXISTS cohort_summary;
CREATE VIEW cohort_summary AS
SELECT sample, treat, COUNT(*) AS participants,
 AVG(age) AS mean_age, AVG(education) AS mean_education,
 AVG(re74) AS pretreatment_earnings_1974,
 AVG(re75) AS pretreatment_earnings_1975,
 AVG(re78) AS outcome_earnings_1978
FROM participants GROUP BY sample,treat;
