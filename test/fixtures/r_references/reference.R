# Reference values for dml_ts.validation.classical_estimators.
# Usage, from this folder: Rscript reference.R > reference.txt
suppressMessages({library(hdm); library(Matching)})
cat("versions hdm", as.character(packageVersion("hdm")),
    "Matching", as.character(packageVersion("Matching")), "\n")

a <- unname(as.matrix(read.csv("lasso.csv", header = FALSE)))
y <- a[, 1]; d <- a[, 2]; x <- a[, -(1:2)]
cat("outcome_columns", which(rlasso(x, y)$index), "\n")
cat("treatment_columns", which(rlasso(x, d)$index), "\n")
r <- rlassoEffect(x, y, d, method = "double selection")
cat(sprintf("double_selection %.12f %.12f\n", r$alpha, r$se))

b <- unname(as.matrix(read.csv("matching.csv", header = FALSE)))
for (target in c("ATE", "ATT")) for (adjust in c(FALSE, TRUE)) for (m in c(1, 4)) {
  r <- Match(Y = b[, 1], Tr = b[, 2], X = b[, 3:5], estimand = target, M = m,
             BiasAdjust = adjust, Var.calc = m, Weight = 1, distance.tolerance = 1e-10)
  cat(sprintf("matching_%s_%d_%s %.12f %.12f\n", target, m, adjust, r$est, r$se))
}
