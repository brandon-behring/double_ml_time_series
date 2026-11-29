# Runs Appendix A's Julia listing of the DML estimator exactly as it is printed.
#
# Usage (an environment with MLJ, MLJDecisionTreeInterface and DataFrames):
#     julia --project=<env> docs/audits/2026-11-28_errata_65/appendix_a_julia.jl chapters/appendix_a.tex
#
# The listing is read from the .tex file (the Julia block that defines `fit_dml(dml::DoubleML`).
# `DMLResult` is the struct the appendix defines in its section on type annotations.

using Random, Statistics

tex = read(ARGS[1], String)
blocks = [m.captures[1] for m in eachmatch(r"\\begin\{minted\}(?:\[[^\]]*\])?\{julia\}\n(.*?)\\end\{minted\}"s, tex)]
hits = filter(b -> occursin("function fit_dml(dml::DoubleML", b), blocks)
length(hits) == 1 || error("$(length(hits)) Julia listings define fit_dml(dml::DoubleML; need exactly one")

@kwdef struct DMLResult
    ate::Float64
    se::Float64
    ci_lower::Float64 = ate - 1.96 * se
    ci_upper::Float64 = ate + 1.96 * se
end

include_string(Main, hits[1], "appendix_a.tex: DML estimator (Julia)")

using DataFrames
Tree = @load DecisionTreeClassifier pkg=DecisionTree verbosity=0
Reg = @load DecisionTreeRegressor pkg=DecisionTree verbosity=0

# A heterogeneous effect with mean 1 and a propensity that is not one half.
rng = MersenneTwister(1)
n = 4000
x = randn(rng, n)
e0 = 1 ./ (1 .+ exp.(-(0.5 .+ x)))
T = Int.(rand(rng, n) .< e0)
Y = x .+ (1 .+ x) .* T .+ randn(rng, n)
X = DataFrame(x = x)

dml = DoubleML(propensity_model = Tree(max_depth = 4, min_samples_leaf = 50),
               outcome_model = Reg(max_depth = 4, min_samples_leaf = 50))
result = Base.invokelatest(fit_dml, dml, X, T, Y)
println("Julia $(VERSION), MLJ $(pkgversion(MLJ))")
println("Appendix A's Julia listing as printed: ate = $(round(result.ate, digits = 3)), se = $(round(result.se, digits = 3)) (true ATE 1)")
