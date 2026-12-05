# Interview preparation (keep privately if desired)
1. What problem does CloudOptima solve? Estimate compute demand and compare capacity/cost scenarios.
2. What is EC2? AWS virtual compute service; this prototype uses fictional configurations rather than actual EC2 resources.
3. Right-sizing vs autoscaling? Right-sizing selects capacity per instance; autoscaling adjusts capacity dynamically. Neither is executed here.
4. Why p95? Captures high utilization without relying solely on the maximum; may still miss critical peaks.
5. How is demand estimated? Current vCPU × CPU p95 fraction and RAM × memory p95 fraction.
6. Why 75% target? Configurable illustrative headroom, not a universal rule.
7. Why can savings be negative? Upsizing may cost more to support demand.
8. What is Random Forest regression? Ensemble of decision trees whose predictions are averaged.
9. Why chronological split? Avoid training on future observations when evaluating past-to-future prediction.
10. What features are used? Sine/cosine hour and weekday; no future utilization inputs.
11. What are MAE, RMSE, R²? Mean absolute error, root mean squared error, and variance explained relative to mean baseline.
12. Why compare a baseline? To see whether the model improves on a simple prediction.
13. What is Isolation Forest? Random partition trees isolate unusual points in fewer splits.
14. What is contamination? Approximate expected fraction flagged as anomalous, not measured attack probability.
15. Why no anomaly accuracy? No labelled ground truth.
16. How would real AWS integration work? Read CloudWatch metrics and pricing with least-privilege IAM; memory usually requires agent metrics. Validate before applying changes.
17. What does Streamlit do? Runs Python UI and analysis in one app; no custom REST backend.
18. What are limitations? Synthetic data, reference prices, calendar-only forecast, no automated actions.
19. Explain code: engine.py contains pure analysis functions; app.py handles input and display; tests verify key invariants.
20. What did you contribute? Describe your actual testing, modifications and AI-assisted development accurately.
