# Runs Appendix A's Julia listing of the DML estimator exactly as it is printed, and checks it.
#
# Usage (an environment with MLJ, MLJDecisionTreeInterface and DataFrames), from the repository root:
#     julia --project=<env> docs/audits/2026-11-28_errata_65/appendix_a_julia.jl [chapters/appendix_a.tex]
#
# Every Julia block of the .tex file is parsed. The estimator listing (the block that defines
# `fit_dml(dml::DoubleML`) is evaluated alone in a fresh module, so nothing that the appendix does
# not print is defined before it; the script then calls it on data it makes. It also checks that
# every printed `fit_dml` has the estimator's arguments, and makes, from Julia, the call that the
# PythonCall listing prints. The script exits non-zero if a check fails.

const TEX = read(isempty(ARGS) ? "chapters/appendix_a.tex" : ARGS[1], String)
listings(lang) = [m.captures[1] for m in eachmatch(
    Regex("\\\\begin\\{minted\\}(?:\\[[^\\]]*\\])?\\{$lang\\}\\n(.*?)\\\\end\\{minted\\}", "s"), TEX)]
const FAILURES = String[]
function check(ok, what)
    println("   [", ok ? "ok" : "FAIL", "] ", what)
    ok || push!(FAILURES, what)
end

# 0. Syntax of every Julia block, and the arguments of every printed `fit_dml`.
function parse_errors(ex)
    ex isa Expr || return 0
    ex.head in (:error, :incomplete) && return 1
    return sum(parse_errors, ex.args; init = 0)
end
argname(a) = a isa Symbol ? a : argname(a.args[1])   # strips `::Type` and `= default`
function fit_dml_signatures(ex, found = [])
    ex isa Expr || return found
    if ex.head == :function
        call = ex.args[1]
        call isa Expr && call.head == :(::) && (call = call.args[1])   # a return-type annotation
        if call isa Expr && call.head == :call && call.args[1] == :fit_dml
            params = [a for a in call.args[2:end] if a isa Expr && a.head == :parameters]
            positional = [argname(a) for a in call.args[2:end] if !(a isa Expr && a.head == :parameters)]
            keywords = [argname(k) for p in params for k in p.args]
            push!(found, (positional, keywords))
        end
    end
    foreach(a -> fit_dml_signatures(a, found), ex.args)
    return found
end
julia_blocks = listings("julia")
println("0. the appendix's Julia blocks")
check(all(b -> parse_errors(Meta.parseall(b)) == 0, julia_blocks), "all $(length(julia_blocks)) Julia blocks parse")
signatures = reduce(vcat, [fit_dml_signatures(Meta.parseall(b)) for b in julia_blocks])
println("   printed definitions of fit_dml (positional; keyword arguments): ", signatures)
check(length(signatures) >= 1 && allequal(signatures), "every printed fit_dml has the same arguments")

hits = filter(b -> occursin("function fit_dml(dml::DoubleML", b), julia_blocks)
length(hits) == 1 || error("$(length(hits)) Julia listings define fit_dml(dml::DoubleML; need exactly one")
const L = Module(:EstimatorListing)   # a fresh module: nothing from this script is visible in it
include_string(L, hits[1], "appendix_a.tex: DML estimator (Julia)")

# The caller's side: data and models, defined after the listing.
using DataFrames, MLJ, Random
Tree = @load DecisionTreeClassifier pkg=DecisionTree verbosity=0
Reg = @load DecisionTreeRegressor pkg=DecisionTree verbosity=0
println("   Julia $(VERSION), MLJ $(pkgversion(MLJ)), the estimator listing evaluated alone")

# 1. A heterogeneous effect with mean 1 and a propensity that is not one half.
rng = MersenneTwister(1)
n = 4000
x = randn(rng, n)
e0 = 1 ./ (1 .+ exp.(-(0.5 .+ x)))
T = Int.(rand(rng, n) .< e0)
Y = x .+ (1 .+ x) .* T .+ randn(rng, n)
X = DataFrame(x = x)
dml = L.DoubleML(propensity_model = Tree(max_depth = 4, min_samples_leaf = 50),
                 outcome_model = Reg(max_depth = 4, min_samples_leaf = 50))
result = L.fit_dml(dml, X, T, Y)
println("1. Appendix A's Julia listing as printed, decision trees: ate = $(round(result.ate, digits = 3)), ",
        "se = $(round(result.se, digits = 3)) (true ATE 1)")
check(result isa L.DMLResult, "fit_dml returns the listing's own DMLResult")
check(abs(result.ate - 1) < 3 * result.se, "the estimate is within 3 standard errors of the true ATE")

# 2. The call that the PythonCall listing prints, made from Julia with the same names.
py = filter(b -> occursin("juliacall", b), listings("python"))
length(py) == 1 || error("$(length(py)) Python listings use juliacall; need exactly one")
call = match(r"(\w+) = jl\.fit_dml\(([^)]*)\)", py[1])
println("2. the PythonCall listing's call: ", call === nothing ? "none found" : call.match)
names_in_scope = Dict("dml" => dml, "X" => X, "T" => T, "Y" => Y)
args = call === nothing ? String[] : String.(strip.(split(call[2], ",")))
check(call !== nothing && all(in(keys(names_in_scope)), args), "it passes the estimator's arguments, by the listing's names")
if call !== nothing && all(in(keys(names_in_scope)), args)
    res = L.fit_dml((names_in_scope[a] for a in args)...)
    fields = unique([m[1] for m in eachmatch(Regex("\\b$(call[1])\\.(\\w+)"), py[1])])
    check(!isempty(fields) && all(f -> hasproperty(res, Symbol(f)), fields),
          "the fields it reads ($(join(fields, ", "))) exist on what fit_dml returns")
end

# 3. Y = T: with one regression in each arm the AIPW score is 1 for every row, whatever the propensity.
#    The old pooled score would not be exactly 1 here.
n3 = 1000
T3 = Int.(rand(MersenneTwister(3), n3) .< 0.7)
r3 = L.fit_dml(L.DoubleML(propensity_model = ConstantClassifier(),
                          outcome_model = DeterministicConstantRegressor()),
               DataFrame(x = randn(MersenneTwister(4), n3)), T3, Float64.(T3))
println("3. Y = T, constant models: ate = $(r3.ate), se = $(r3.se)")
check(r3.ate == 1 && r3.se == 0, "the listing computes the AIPW score with one regression in each arm (ate 1, se 0)")

# 4. Ten rows whose two treated rows are the first test fold of the listing's split.
first_test = first(MLJ.MLJBase.train_test_pairs(CV(nfolds = 5, shuffle = true, rng = MersenneTwister(0)), 1:10))[2]
T4 = zeros(Int, 10)
T4[first_test] .= 1
message = try
    L.fit_dml(L.DoubleML(propensity_model = Tree(), outcome_model = Reg()),
              DataFrame(x = collect(1.0:10)), T4, Float64.(T4))
    "no error"
catch err
    sprint(showerror, err)
end
println("4. treated rows $(first_test), the first test fold: ", message)
check(occursin("a training fold lacks a treatment arm", message), "the listing refuses a training fold without treated rows")

if isempty(FAILURES)
    println("all checks passed")
else
    println("$(length(FAILURES)) check(s) failed: ", join(FAILURES, "; "))
    exit(1)
end
