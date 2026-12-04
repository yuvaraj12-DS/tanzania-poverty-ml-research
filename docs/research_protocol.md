# Research Protocol

## Predicting Multidimensional Poverty and Examining Economic Growth Dynamics in Tanzania

**Comparative study of five machine-learning classifiers and Logistic Regression**

| Protocol field | Current specification |
|---|---|
| Country | United Republic of Tanzania |
| Proposed overall study period | 1970–2025, subject to source-specific data coverage |
| Research design | Quantitative, observational, secondary-data study |
| Main analytical units | Household/survey record for multidimensional poverty; country-year for macroeconomic analysis |
| Poverty measurement framework | Alkire–Foster (AF) method |
| Predictive models | CatBoost, XGBoost, Support Vector Machine (SVM), Random Forest, LightGBM |
| Benchmark model | Binary Logistic Regression |
| Protocol version | 0.1 – initial working draft |
| Status | Scope agreed; data feasibility and operational definitions pending verification |

---

## 1. Background and rationale

Poverty is multidimensional: income or expenditure alone does not describe all deprivations experienced by households and individuals. This study will use the Alkire–Foster (AF) framework to identify overlapping deprivations across health, education and living standards. The resulting poverty classification will provide the outcome for a comparative prediction exercise.

The study will compare five machine-learning classifiers—CatBoost, XGBoost, SVM, Random Forest and LightGBM—with Binary Logistic Regression as the benchmark. The comparison will examine predictive performance and the contribution of eligible household and socioeconomic characteristics. The study will also examine Tanzania's economic growth and selected macroeconomic and national poverty trends.

These are related but analytically distinct workstreams. Household survey records will support the household-level poverty measurement and prediction work. National macroeconomic indicators will support the country-level growth analysis. The two levels will not be merged into an artificial household dataset.

This protocol is based on the supplied reference document, `Res.docx` (Chapter 2: Research Methodology), while recording methodological corrections and decisions that require verification before analysis.

## 2. Research aim

To examine multidimensional poverty and economic growth dynamics in Tanzania by constructing an Alkire–Foster-based poverty measure, developing and comparing machine-learning and Logistic Regression models for household poverty prediction, and analysing national economic and poverty trends.

## 3. Specific objectives

1. **Measure multidimensional poverty.** Construct a household-level multidimensional poverty measure for Tanzania using the Alkire–Foster methodology across the dimensions of health, education and living standards.
2. **Examine poverty patterns.** Describe the distribution and intensity of multidimensional poverty across available household characteristics, geographical regions and rural–urban settings.
3. **Analyse economic growth dynamics.** Examine trends in economic growth and selected macroeconomic indicators, and assess how they move alongside available national poverty indicators over time.
4. **Develop predictive models.** Develop five machine-learning classifiers—CatBoost, XGBoost, SVM, Random Forest and LightGBM—and a Binary Logistic Regression benchmark to predict household multidimensional poverty status.
5. **Compare predictive performance.** Evaluate all six models using consistent data partitions, validation procedures and appropriate classification metrics.
6. **Examine predictive contributions and subgroup differences.** Identify eligible characteristics that contribute to model predictions and assess whether predictive performance or important predictors differ across rural–urban settings and geographical regions, subject to sample size and data availability.
7. **Discuss policy implications.** Interpret the findings in relation to poverty reduction, inclusive economic growth and sustainable development in Tanzania, while distinguishing predictive associations from causal effects.

## 4. Research questions

- **RQ1.** What is the extent and intensity of multidimensional poverty in Tanzania, as measured using the specified Alkire–Foster framework?
- **RQ2.** How does multidimensional poverty vary across household characteristics, geographical regions and rural–urban settings?
- **RQ3.** What patterns are observed in Tanzania's economic growth and selected macroeconomic indicators, and how do these relate to available national poverty trends?
- **RQ4.** How accurately can machine-learning algorithms predict household multidimensional poverty status?
- **RQ5.** Which of the five machine-learning algorithms performs best in comparison with Binary Logistic Regression under a consistent evaluation design?
- **RQ6.** Which eligible household and socioeconomic characteristics contribute most to the models' poverty predictions?
- **RQ7.** Do model performance and important predictive characteristics differ between rural and urban households or across regions?
- **RQ8.** What implications do the findings have for poverty reduction and inclusive economic development in Tanzania?

## 5. Scope and boundaries

### 5.1 Geographic scope

The study focuses on Tanzania. The exact geographical coverage—Mainland Tanzania only or Mainland Tanzania and Zanzibar—will be stated according to the coverage of each selected survey and macroeconomic source. Results from sources with different geographic coverage will not be treated as directly comparable without qualification.

### 5.2 Time scope

The reference document proposes **1970–2025**. This will remain the proposed overall period for the study's historical and macroeconomic context. It is not a claim that comparable household microdata exist for every year in that interval.

Each dataset and indicator will have its own verified coverage period. Household surveys are expected to be available for selected survey rounds rather than as a continuous annual series. The analysis will report the actual survey years and will not interpolate or manufacture household observations for missing years. Macro indicators may cover longer annual periods, but their start and end dates will be recorded separately by series.

### 5.3 Analytical workstreams

**Workstream A — Household multidimensional poverty and prediction**

- Assess the suitability and documentation of household survey microdata.
- Define deprivation indicators and construct the AF deprivation score and poverty status.
- Estimate poverty incidence, intensity and the adjusted headcount ratio (MPI), with an appropriate treatment of survey weights and household size.
- Describe subgroup patterns.
- Train and compare the six specified classification models.

**Workstream B — National economic growth and poverty trends**

- Assemble suitable national-level annual macroeconomic and poverty indicators.
- Describe long-run and shorter-run trends over the years for which comparable data exist.
- Examine descriptive relationships between economic growth, selected macroeconomic indicators and national poverty measures.
- Avoid causal interpretation unless a separate, defensible causal research design is developed and approved.

The workstreams may be discussed together in the final interpretation, but country-year observations will not be merged with household records as if they represented the same unit of analysis.

### 5.4 Intended outputs

The intended outputs are a reproducible Python research project, documented data and variable inventories, analysis notebooks and reusable source code, publication-ready tables and figures, model evaluation results, and a structured research report. The reference scope mentions a report of approximately 60 pages; the final length will depend on the verified data, analyses and appendices.

## 6. Conceptual and measurement framework

### 6.1 Alkire–Foster measurement

The AF framework will be used to identify deprivation in individual indicators, aggregate weighted deprivations into a deprivation score, apply a poverty cutoff, and calculate aggregate multidimensional poverty measures.

The initial framework follows three dimensions:

| Dimension | Candidate indicators in the reference framework | Initial status |
|---|---|---|
| Health | Nutrition; child mortality | Proposed indicators; definitions and availability to be checked |
| Education | Years of schooling; school attendance | Proposed indicators; definitions and availability to be checked |
| Living standards | Cooking fuel; sanitation; drinking water; electricity; housing; assets | Proposed indicators; definitions and availability to be checked |

This is a proposed global-MPI-style, ten-indicator structure. The reference document also mentions health-service access in some places. It will not be added as an eleventh indicator automatically. Any departure from the ten-indicator structure must be justified, documented and accompanied by a clear weighting scheme.

The initial benchmark specification is equal weight across the three dimensions, with equal weights among indicators within each dimension. Under that specification, each dimension receives one-third of the total weight. The final indicator definitions, deprivation cutoffs, coding rules and weights must be confirmed against the selected survey instruments and the chosen methodological standard before the MPI is calculated.

The reference document proposes the poverty cutoff **k = 0.33 (one-third)**. This will be the initial benchmark. The household is classified as multidimensionally poor when its weighted deprivation score is greater than or equal to the selected cutoff; it is non-poor when its score is below that cutoff. The threshold and indicator definitions will be subjected to appropriate sensitivity or robustness checks.

### 6.2 Measures to report

Subject to the final weighting and survey design, the measurement stage will report:

- **H — Incidence/headcount ratio:** the proportion of the relevant population identified as multidimensionally poor.
- **A — Intensity:** the average share of weighted indicators in which multidimensionally poor people are deprived.
- **MPI (adjusted headcount ratio):** the product of incidence and intensity, `MPI = H × A`.
- Indicator and subgroup contributions, where the data and weighting design support valid estimates.

The household deprivation score, poverty status, incidence, intensity and aggregate MPI are different quantities and will be labelled separately. In particular, a household's deprivation score will not be called the aggregate MPI.

The target estimand must be explicit: household-level poverty prevalence and person-level population poverty prevalence are not interchangeable. The calculation will specify whether household survey weights alone or weights adjusted to represent people (including household size where appropriate) are used for each reported statistic. The choice will follow the survey documentation and the intended estimand.

### 6.3 Unit of analysis and indicator construction

The working unit for prediction is a household/survey record, conditional on the structure of the chosen microdata. Some AF indicators may be measured at the individual or child level and then require a documented household aggregation rule. Such rules will be fixed before model training and applied consistently.

No indicator will be assigned a deprivation cutoff merely because a variable with a similar name exists in a dataset. The operational definition, reference population, valid response codes, missing-value treatment and aggregation rule must be documented for every indicator.

## 7. Data sources and acquisition principles

The reference document names World Bank, UNDP/OPHI, TDHS, UNCTAD and other United Nations sources. The following are candidate source families, not yet a confirmed final dataset list:

| Source family | Potential role | Access/acquisition status |
|---|---|---|
| Tanzania National Panel Survey (NPS) and other official household surveys | Household-level poverty measurement, socioeconomic predictors and possible poverty dynamics | Candidate only; verify wave availability, microdata access, survey design, variable coverage and comparability |
| Tanzania Demographic and Health Survey (TDHS) | Health, education, household conditions and supplementary poverty-related indicators | Candidate only; verify survey rounds, registration/approval requirements, unit of observation and indicator suitability |
| World Bank World Development Indicators and relevant poverty databases | Macroeconomic series and selected national poverty indicators | Candidate; use an official API or documented download where available |
| UNDP / OPHI | Global MPI definitions, country profiles and published aggregate MPI estimates | Candidate reference source; aggregate estimates are not household-level training data |
| UNCTAD | Trade, investment and other development-related macro indicators | Candidate; verify series definitions and coverage |
| IMF | Macroeconomic indicators and supporting national series | Candidate; verify definitions, coverage and source metadata |
| United Nations / SDG databases | Selected development and SDG indicators | Candidate; verify indicator metadata and consistency |

### 7.1 Acquisition rules

1. Prefer official APIs where a stable, documented API is available and suitable.
2. Download household microdata from the official provider and follow registration, approval, licensing and citation requirements.
3. Use official manual downloads where no suitable API is available.
4. Use scraping only when permitted by the source's terms and where a reliable API or direct download is unavailable. Do not bypass access controls or restrictions.
5. Retain source URL, dataset title, download date, release/version, coverage period, geographic scope, licence/access conditions and relevant documentation for every acquired dataset.
6. Keep raw data unchanged. Store reproducible processing code separately.
7. Do not commit restricted microdata, credentials, access tokens or confidential materials to GitHub. Publish only files that the source licence and privacy requirements permit.

### 7.2 Data feasibility checks

Before selecting a dataset for the primary analysis, verify:

- whether the unit of observation is a household, individual, child, facility or country-year;
- survey year/wave and geographic coverage;
- sample design, weights, strata and clusters;
- availability and operational definitions of candidate AF indicators;
- availability of candidate predictors not used in the AF target;
- missingness, valid codes and the possibility of harmonisation across waves;
- repeated-household identifiers, where panel structure exists;
- access conditions and permission for research use and publication.

NPS and TDHS records will not be concatenated as if they were the same households or the same survey design. If both are used, they will be analysed as separate sources or integrated only through an explicitly justified harmonisation/triangulation strategy.

## 8. Predictive modelling plan

### 8.1 Outcome

The primary modelling outcome is binary household multidimensional-poverty status derived from the approved AF specification. The positive class (`1`) will represent multidimensionally poor households, and the negative class (`0`) will represent non-poor households. The outcome coding will be tested before training.

### 8.2 Models

The required comparison consists of six models:

1. Binary Logistic Regression — benchmark model.
2. Random Forest.
3. Support Vector Machine (SVM).
4. XGBoost.
5. LightGBM.
6. CatBoost.

The five machine-learning models will be compared against the same Logistic Regression benchmark, using the same outcome definition and consistent validation data. Model-specific preprocessing will be applied where needed; for example, feature scaling is relevant to SVM and Logistic Regression but is generally not required by tree-based models.

### 8.3 Predictor eligibility and target leakage

A key risk is target leakage. If electricity, sanitation, schooling, nutrition or other variables are used to construct the AF outcome, feeding those same variables directly into the main prediction model can allow the model to reproduce the poverty rule rather than predict poverty from independent information.

The primary operational prediction model will therefore exclude variables that directly define the AF target. Candidate predictors may include household composition, age and sex of the household head, employment/livelihood characteristics, location and other baseline socioeconomic characteristics, but each variable's eligibility will be checked against the final MPI definition and the intended prediction time.

Any optional diagnostic model that includes target-defining indicators must be clearly separated from the primary operational model and must not be presented as evidence of real-world advance prediction.

### 8.4 Data splitting and validation

The final validation design will depend on whether the chosen dataset is a repeated cross-section or a panel:

- Use a held-out test set that is not used for feature selection, tuning or threshold selection.
- Use cross-validation within the training data for model selection and tuning.
- If households recur across waves, prevent the same household from appearing in both training and test data when that would cause leakage; use group-based or time-based validation as appropriate.
- If the research question includes prediction in later survey rounds, evaluate temporal generalisation using an appropriate wave-based holdout where data permit.
- If regional generalisation is an objective and sample sizes permit, consider a geographically held-out assessment.
- Fit imputation, scaling, encoding, feature selection and resampling steps using training data only, within each validation fold.

The exact split proportions and fold structure will be chosen after inspecting sample sizes, survey design and panel identifiers. They will be recorded before final model evaluation.

### 8.5 Class imbalance and survey design

Class imbalance will be assessed rather than assumed. SMOTE will not be applied automatically. Alternatives such as class weighting, careful threshold selection and resampling confined to training folds will be assessed. Any resampling method must be appropriate for the variable types and survey structure.

Survey weights, stratification and clustering will be considered in measurement and evaluation. The use of weights during model fitting and the use of weights in reported performance metrics will be documented separately. Where an algorithm or evaluation method cannot appropriately incorporate the survey design, the limitation and any sensitivity analysis will be reported.

### 8.6 Evaluation metrics

Accuracy will not be used alone. The comparison will consider, where class counts permit:

- confusion matrix;
- precision;
- recall/sensitivity for the multidimensionally poor class;
- F1-score;
- specificity;
- balanced accuracy;
- ROC-AUC;
- precision–recall AUC;
- probability calibration, where appropriate.

Recall for poor households is important because false negatives represent poor households classified as non-poor. However, the final decision threshold will be selected using validation data and an explicitly stated balance of error costs; it will not automatically be fixed at 0.50 for every model.

### 8.7 Model interpretation and subgroup analysis

Model interpretation may use permutation importance, SHAP values or other suitable methods, selected according to the model and data. These measures describe model behaviour and predictive contribution; they do not establish causal effects.

Subgroup performance will be assessed for rural/urban settings and regions only where definitions are comparable and sample sizes are adequate. Unstable subgroup estimates will be identified and not over-interpreted.

## 9. Economic growth and national poverty analysis

The macroeconomic workstream will use country-level time series with documented definitions and coverage. Candidate indicators may include real GDP growth, GDP per capita, inflation, employment/unemployment, foreign direct investment, trade and inequality, subject to reliable data availability and relevance to the research questions.

The analysis will begin with data coverage checks, plots and descriptive summaries. Any statistical relationship analysis will account for time-series properties and the limited number of observations. Series measured at different frequencies or using inconsistent definitions will not be compared as if they were directly equivalent.

National monetary poverty measures, global MPI estimates and the study's own survey-based AF estimates are distinct measures. They will be clearly labelled and will not be treated as interchangeable. Where an aggregate poverty series and macroeconomic series overlap in time, their relationship may be described or modelled with appropriate caution. Such country-level associations do not demonstrate that economic growth caused a change in a household's poverty status.

## 10. Statistical and computational quality controls

The analysis will follow these safeguards:

1. Maintain a data-source register and a variable dictionary before constructing analysis-ready datasets.
2. Preserve raw data and make transformations reproducible.
3. Check duplicates, impossible values, inconsistent category codes, missing data and outliers using documented rules.
4. Check survey weights, strata, clusters and household/person identifiers against official documentation.
5. Confirm the AF deprivation coding, weights, score, poverty classification and aggregate estimates with independent test calculations.
6. Correctly classify non-poor observations as those with a deprivation score below the poverty cutoff; do not repeat the classification typo present in the reference document.
7. Prevent target leakage and train/test contamination in feature selection and preprocessing.
8. Set random seeds where applicable and record package versions and model parameters.
9. Save model metrics, predictions and plots from reproducible scripts/notebooks.
10. Record any deviation from this protocol in the decision log and update the protocol version.

## 11. Ethics, privacy, licensing and responsible interpretation

The study will use secondary data. All data access conditions, licences, acknowledgements and citation requirements will be respected. Restricted microdata will be stored locally in an appropriate location and excluded from public version control. No attempt will be made to identify survey respondents or households.

Results will be reported at a level consistent with provider rules and disclosure risks. Small-cell or geographically detailed results will be reviewed before publication. Predictive models will not be described as causal models. Policy implications will be framed as evidence about measured deprivation, trends, predictive associations and possible targeting considerations—not as proof that a particular intervention will reduce poverty.

## 12. Limitations anticipated before data acquisition

The following are anticipated risks, not confirmed findings:

- The 1970–2025 period may be achievable for some macroeconomic series but is unlikely to represent continuous annual household survey microdata.
- Household survey waves may differ in sampling design, indicator wording, age coverage, definitions and geographic coverage.
- Some candidate AF indicators may be unavailable or not comparable across the selected waves.
- A study-specific MPI may not be directly comparable with Tanzania's official national MPI or the global MPI unless definitions and weights match.
- Survey design and weights may limit the range of machine-learning procedures that can be applied without approximation.
- A small number of survey rounds may restrict temporal validation and analysis of long-run household poverty transitions.
- Predictive importance measures are not causal effects.
- Country-level relationships between macroeconomic growth and poverty indicators may be affected by confounding, data revisions, structural breaks and differences in measurement.

These limitations will be revised after the data feasibility assessment.

## 13. Planned project workflow

1. Finalise this protocol and record approved changes.
2. Set up the VS Code project, Python environment, Git repository and reproducible folder structure.
3. Conduct a focused literature review and build the source register.
4. Audit candidate datasets and create a variable-availability/harmonisation matrix.
5. Acquire permitted datasets and preserve raw files with documentation.
6. Inspect, clean and prepare data with a reproducible data dictionary.
7. Conduct exploratory analysis of household and macroeconomic data separately.
8. Construct and validate the AF poverty measure.
9. Analyse economic growth and national poverty trends.
10. Develop, tune and evaluate the six predictive models.
11. Interpret model results and perform justified subgroup/robustness analyses.
12. Prepare the research report, figures, tables, references and reproducible GitHub documentation.

## 14. Decisions to confirm during the data-feasibility phase

The following are intentionally left open until the source documentation and actual data have been inspected:

| Decision | Current position | Evidence needed to finalise |
|---|---|---|
| Primary household dataset | NPS is a leading candidate; TDHS is a possible supplementary source | Available waves, access approval, unit of analysis, survey design and indicator coverage |
| Geographic coverage | Tanzania; Mainland/Zanzibar coverage to be verified | Survey and source documentation |
| Household survey years | Selected waves, not presumed annual | Official survey catalogues and metadata |
| AF indicator definitions | Ten-indicator global-MPI-style structure is the initial benchmark | Question wording, response codes, age/population eligibility and comparability |
| Health-service access | Mentioned in parts of the reference, but not included automatically in the ten-indicator benchmark | Conceptual justification and comparable data availability |
| AF weights and cutoff | Equal dimension weighting and k = 1/3 are initial benchmark choices | Confirm chosen MPI standard; complete robustness analysis |
| Poverty estimand | Distinguish household prevalence from person-level population prevalence | Survey weight documentation and intended reporting population |
| Predictor list | Exclude variables directly used to define the target in the primary operational model | Final AF specification and prediction-time logic |
| Panel/time validation | Conditional on repeated household identifiers and survey waves | Data structure and sample sizes |
| Macro indicator set | Candidate series from World Bank, IMF, UNCTAD and UN sources | Availability, definitions, frequency and source consistency |
| 1970–2025 coverage | Retain as proposed contextual period | Verified source-specific start/end dates; report gaps transparently |

## 15. Change-control and decision log

This protocol is a living research document. Changes will be made when data access, source documentation, client requirements or methodological checks require a revision. Each material change must include the date, protocol version, decision, reason and affected analysis components.

| Date | Version | Decision/change | Reason and impact |
|---|---|---|---|
| 2026-12-04 | 0.1 | Initial scope and research questions formalised; household poverty analysis and national growth analysis kept as distinct workstreams | Establishes a defensible starting design based on the reference document and agreed project scope |

---

## Reference document

`Res.docx` — Chapter 2, Research Methodology (user-supplied foundational reference). This protocol treats it as the project's starting reference, not as an error-free or fully verified empirical specification. Specific data claims, literature claims and reported statistics from that document must be checked against their original sources before they are repeated in the final report.
