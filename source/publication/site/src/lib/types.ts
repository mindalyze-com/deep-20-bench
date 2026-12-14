export interface SiteMetadata {
  title: string;
  short_title: string;
  description: string;
  base_path: string;
  creator_name: string;
  citation_label: string;
}

export interface ScorePolicy {
  version: "average-then-average-v1";
  failure_penalty_offset: number;
}

export interface ReleaseContract {
  game_rules: {
    max_consecutive_contract_violations: number;
    reveal_entity_type: boolean;
    final_guess_after_limit: boolean;
  };
  prompts: Record<"guesser" | "oracle" | "recovery" | "reviewer" | "judge" | "validator", string>;
  additional_prompt_versions?: ReleaseContract["prompts"][];
  subject_identities: { target_id: string; identity_hash: string }[];
  oracle_configuration_hash: string;
  oracle_contract_hash?: string | null;
  validator_configuration_hash: string;
}

export interface AcceptedReleaseRevision extends ReleaseContract {
  revision_id: string;
  oracle_contract_hash: string;
}

export interface CohortConfig {
  cohort_id: string;
  display_name: string;
  edition_id: string;
  edition_label: string;
  edition_status: "current" | "previous";
  eligibility: { kind: "historical_standard" } | (ReleaseContract & {
    kind: "qualified_release";
    accepted_revisions?: AcceptedReleaseRevision[];
  });
  benchmark_id: string;
  benchmark_version: number;
  target_ids: string[];
  iterations: number;
  base_seed: number;
  max_questions: number;
  model_ids: string[];
}

export interface DatasetProvenance {
  built_at: string;
  source_run_count: number;
  official_run_count: number;
  lab_run_count: number;
  latest_completed_at: string | null;
  subject_catalog_hash: string;
}

export interface Winner {
  model_ids: string[];
  display_names: string[];
  question_score: string;
  joint: boolean;
}

export interface PublicModel {
  model_id: string;
  display_name: string;
  route: string;
  provider: string;
  reasoning_effort: string;
  seed_capability: string;
  configuration_hash: string;
}

export interface ContractReliability {
  evaluated_outputs: number;
  valid_outputs: number;
  violations: number;
  counted_penalties: number;
  affected_trials: number;
  compliance_rate: string | null;
  status: "clean" | "breached" | "not_evaluable";
}

export interface QuestionScoreConfidenceInterval {
  confidence_level: string;
  method: "stratified-welch-t-v1";
  estimate: string;
  lower: string;
  upper: string;
  standard_error: string;
  degrees_of_freedom: string | null;
  subject_count: number;
  trial_count: number;
}

export type EfficiencyStatus =
  | "ranked"
  | "question_score_unavailable"
  | "recorded_guesser_cost_unavailable"
  | "no_terminal_episodes"
  | "no_guesser_calls";

export interface LeaderboardRow {
  is_latest?: boolean;
  rank: number | null;
  model: PublicModel;
  efficiency_rank: number | null;
  ideal_distance_rank: number | null;
  product_efficiency_rank: number | null;
  pareto_efficient: boolean;
  status: "evaluated" | "awaiting_official_run";
  execution_id: string | null;
  completed_at: string | null;
  question_score: string | null;
  question_score_confidence_interval: QuestionScoreConfidenceInterval | null;
  success_rate: string | null;
  total_cost_usd: string | null;
  guesser_cost_per_episode_usd: string | null;
  full_cost_per_episode_usd: string | null;
  runtime_per_episode_ms: string | null;
  guesser_think_time_per_episode_ms: string | null;
  guesser_latency_per_call_ms: string | null;
  ideal_distance_score: string | null;
  normalized_question_score: string | null;
  normalized_guesser_cost: string | null;
  cost_adjusted_question_score: string | null;
  efficiency_status: EfficiencyStatus;
  successful: number;
  terminal_trials: number;
  contract: ContractReliability | null;
}

export interface PublicRunCostTotals {
  guesser: string;
  primary_oracle: string;
  reviewer: string;
  judge: string;
  validator: string;
  total: string;
}

export interface PublicExcludedRepairCost {
  cost_usd: string;
  superseded_attempts: number;
  affected_trials: number;
}

export interface PublicRunTotals {
  costs_usd: PublicRunCostTotals;
  excluded_repair?: PublicExcludedRepairCost;
  total_tokens: number;
  runtime_ms: number;
  guesser_think_time_ms: number;
  guesser_calls: number;
}

export interface PublicRunComparison {
  guesser_cost_per_episode_usd: string | null;
  full_cost_per_episode_usd: string | null;
  support_cost_per_episode_usd: string | null;
  support_cost_share: string | null;
  runtime_per_episode_ms: string | null;
  guesser_think_time_per_episode_ms: string | null;
  guesser_latency_per_call_ms: string | null;
  cost_adjusted_question_score: string | null;
  efficiency_status: EfficiencyStatus;
}

export interface PublicRunModel {
  role: "guesser" | "oracle" | "reviewer" | "judge" | "validator";
  configuration_id: string | null;
  requested_model: string;
  requested_provider: string;
  provider_routing: "exact" | "automatic";
  resolved_models: string[];
  resolved_providers: string[];
  reasoning_effort: string;
  prompt_version: string | null;
  prompt_versions?: string[];
  calls: number;
  cost_usd: string;
  providers: ResolvedProviderUsage[];
  unreported_calls: number;
  fallback_calls: number;
}

export interface PublicRunSummary {
  execution_id: string;
  model_id: string;
  model_name: string;
  benchmark_id: string;
  benchmark_name: string;
  classification: "official" | "lab";
  reason_codes: string[];
  completed_at: string;
  created_at: string;
  git_commit: string;
  benchmark_mode: string;
  target_ids: string[];
  iterations: number;
  base_seed: number;
  max_questions: number;
  success_rate: string | null;
  question_score: string | null;
  question_score_confidence_interval: QuestionScoreConfidenceInterval | null;
  total_cost_usd: string;
  successful: number;
  model_failed: number;
  infrastructure_failed: number;
  terminal_trials: number;
  contract: ContractReliability;
  totals: PublicRunTotals;
  comparison: PublicRunComparison;
  models: PublicRunModel[];
}

export interface PublicSubjectSummary {
  target_id: string;
  display_name: string;
  entity_type: string;
  success_rate: string | null;
  average_questions: string | null;
  successful: number;
  model_failed: number;
  infrastructure_failed: number;
  contract: ContractReliability;
}

export interface PublicTrialSummary {
  trial_id: string;
  trial_number: number;
  status: "success" | "model_failure" | "infrastructure_failure";
  counted_questions: number;
  penalized_questions: string | null;
  cost_usd: string;
  duration_ms: number;
  contract: ContractReliability | null;
  failure_code: string | null;
}

export interface PublicEvidence {
  source_url: string;
  excerpt: string;
  validation: "model_reported";
  kind?: "quotation" | "source_summary";
}

export type PublicOracleCacheSource = PublicHistoricalOracleCacheSource | PublicEpisodeOracleCacheSource;

export interface PublicEpisodeOracleCacheSource {
  scope: "same_episode";
  target_id: string;
  episode_id: string;
  turn_number: number;
  question: string;
  answered_at: string;
}

export interface PublicHistoricalOracleCacheSource {
  scope?: "historical" | "same_execution";
  execution_id: string;
  model_id: string;
  benchmark_id: string;
  target_id: string;
  trial_id: string;
  episode_id: string;
  turn_number: number;
  question: string;
  answered_at: string;
}

export interface PublicActionTurn {
  oracle_cache?: PublicOracleCacheSource | null;
  turn_type: "action";
  turn_number: number;
  action: "ASK" | "GUESS";
  question: string | null;
  guess_name: string | null;
  guess_description: string | null;
  adjudicator: "oracle" | "guess_validator";
  answer: "YES" | "RATHER_YES" | "RATHER_NO" | "NO" | "UNKNOWN";
  validator_explanation: string | null;
  counted: boolean;
  counted_questions: number;
  evidence: PublicEvidence[];
  recorded_output: string | null;
}

export interface PublicContractViolationTurn {
  turn_type: "contract_violation";
  turn_number: number;
  violation_code: "invalid_guesser_output";
  violation_kind:
    | "invalid_json"
    | "invalid_action"
    | "output_limit_exceeded"
    | "empty_output"
    | "incomplete_output";
  feedback_event: "FORMAT_ERROR" | null;
  counted: boolean;
  counted_questions: number;
  rejected_outputs: PublicRejectedOutput[];
}

export interface PublicRejectedOutput {
  attempt_number: number;
  finish_reason: string | null;
  text: string;
}

export type PublicTurn = PublicActionTurn | PublicContractViolationTurn;

export interface PublicComponentTelemetry {
  calls: number;
  cost_usd: string;
  latency_ms: number;
  total_tokens: number;
  input_tokens: number;
  cached_input_tokens: number;
  cache_write_tokens: number;
  output_tokens: number;
  reasoning_tokens: number;
  estimated_cache_savings_usd: string;
}

export interface ResolvedProviderUsage {
  provider: string;
  calls: number;
  cost_usd: string;
  latency_ms: number;
}

export interface PublicGuesserDisclosure {
  system_message: string;
  begin_message: string;
  required_formats: {
    ask: string;
    guess: string;
  } | null;
  output_storage: "canonical_structured_action";
}

export interface PublicEpisodeDetail {
  episode_run_id: string;
  episode_id: string;
  subject_name: string;
  subject_description: string;
  subject_reference_url: string | null;
  started_at: string;
  completed_at: string;
  duration_ms: number;
  success: boolean;
  terminal_reason: string;
  scoring_eligible: boolean;
  publication_eligible: boolean;
  total_turns: number;
  counted_questions: number;
  ask_count: number;
  guess_count: number;
  rejected_guess_count: number;
  oracle_unknown_count: number;
  cache_status: string;
  total_cost_usd: string;
  total_tokens: number;
  contract: ContractReliability;
  guesser_disclosure: PublicGuesserDisclosure | null;
  telemetry: {
    guesser: PublicComponentTelemetry;
    oracle: PublicComponentTelemetry;
    validator: PublicComponentTelemetry;
  };
  turns: PublicTurn[];
}

export interface PublicationRunReference {
  execution_id: string;
  model_id: string;
  model_name: string;
  classification: "official" | "lab";
}

export interface ManifestDocument {
  document_type: "manifest";
  schema_version: 2;
  edition_id: string;
  dataset_schema_version: 10;
  site: SiteMetadata;
  score_policy: ScorePolicy;
  active_cohort: CohortConfig;
  provenance: DatasetProvenance;
  winner: Winner | null;
  models: PublicModel[];
  official_runs: PublicationRunReference[];
  lab_runs: PublicationRunReference[];
  downloads?: PublicationDownload[];
}

export interface PublicationDownload {
  path: "deep20bench-v10.json" | "deep20bench-v10.schema.json" | "leaderboard.csv";
  size_bytes: number;
}

export interface AppBuildDocument {
  document_type: "app_build";
  schema_version: 1;
  built_at: string;
}

export interface LeaderboardDocument {
  document_type: "leaderboard";
  schema_version: 4;
  edition_id: string;
  leaderboard: LeaderboardRow[];
  runs?: LeaderboardRow[];
  subject_scores?: PublicSubjectScore[];
}

export interface PublicSubjectScore {
  target_id: string;
  display_name: string;
  average_questions: string;
  round_count: number;
  successful: number;
  shortest_solved: {
    execution_id: string;
    trial_id: string;
    model_name: string;
    counted_questions: number;
  } | null;
}

export interface PublicRepeatAverage {
  execution_id: string;
  model_id: string;
  trial_number: number;
  average_questions: string;
  subject_count: number;
  successful: number;
  model_failed: number;
}

export interface RepeatAveragesDocument {
  document_type: "repeat_averages";
  schema_version: 2;
  edition_id: string;
  averages: PublicRepeatAverage[];
}

export interface ComparisonSubject extends PublicSubjectSummary {
  rounds: PublicTrialSummary[];
}

export interface ComparisonModel {
  result: LeaderboardRow;
  totals: PublicRunTotals;
  subjects: ComparisonSubject[];
}

export interface ComparisonDocument {
  document_type: "comparison";
  schema_version: 1 | 2;
  edition_id: string;
  iterations: number;
  max_questions: number;
  target_ids: string[];
  models: ComparisonModel[];
}

export interface RunDocument {
  document_type: "run";
  schema_version: 4;
  edition_id: string;
  run: PublicRunSummary;
  subjects: PublicSubjectSummary[];
}

export interface SubjectDocument {
  document_type: "subject";
  schema_version: 2;
  edition_id: string;
  execution_id: string;
  target_id: string;
  profile: {
    subject_name: string;
    subject_description: string;
    subject_reference_url: string | null;
  };
  trials: PublicTrialSummary[];
}

export interface EpisodeDocument {
  document_type: "episode";
  schema_version: 3;
  edition_id: string;
  execution_id: string;
  target_id: string;
  trial_id: string;
  episode: PublicEpisodeDetail;
}


export interface EditionReference {
  edition_id: string;
  label: string;
  status: "current" | "previous";
  manifest_path: string;
  leaderboard_path: string;
  repeat_averages_path: string;
  runs: { completed_at?: string; execution_id: string; model_id: string; model_name: string;
    classification: "official" | "lab"; target_ids: string[] }[];
  models: { model_id: string; slug: string }[];
}

export interface EditionsDocument {
  document_type: "editions";
  schema_version: 2;
  default_edition_id: string;
  built_at: string;
  editions: EditionReference[];
}

export interface PublicModelRound {
  target_id: string;
  trial_id: string;
  trial_number: number;
  status: "success" | "model_failure" | "infrastructure_failure";
  terminal_reason: string | null;
  counted_questions: number;
  penalized_questions: string | null;
  rejected_guess_count: number;
  format_errors: number;
}

export interface PublicModelSubjectResult {
  target_id: string;
  display_name: string;
  entity_type: string;
  average_questions: string | null;
  successful: number;
  model_failed: number;
  infrastructure_failed: number;
  rank: number | null;
  ranked_models: number;
  rounds: PublicModelRound[];
}

export interface PublicModelObservation {
  kind:
    | "strongest_subject"
    | "hardest_subject"
    | "fewest_questions"
    | "most_questions"
    | "model_failure"
    | "format_errors"
    | "uneven_subject"
    | "wrong_guesses";
  target_id: string | null;
  value: string | null;
  count: number | null;
  rounds: { target_id: string; trial_id: string }[];
}

export interface ModelDocument {
  document_type: "model";
  schema_version: 1;
  edition_id: string;
  slug: string;
  ranked_models: number;
  iterations: number;
  max_questions: number;
  result: LeaderboardRow;
  subjects: PublicModelSubjectResult[];
  observations: PublicModelObservation[];
  other_editions: {
    edition_id: string;
    edition_label: string;
    slug: string;
    execution_id: string;
    rank: number | null;
    ranked_models: number;
    question_score: string | null;
  }[];
  superseded_runs: { execution_id: string; completed_at: string }[];
  runs?: LeaderboardRow[];
}

export interface ModelIndexDocument {
  document_type: "model_index";
  schema_version: 1;
  edition_id: string;
  models: {
    completed_at?: string | null;
    run_count?: number;
    slug: string;
    model: PublicModel;
    execution_id: string;
    rank: number | null;
    question_score: string | null;
    success_rate: string | null;
    successful: number;
    terminal_trials: number;
  }[];
}
