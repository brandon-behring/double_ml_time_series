# The Julia half of speed.py, which starts it: speed.jl FOLDER SECONDS
using DataFrames, LinearAlgebra, MLJ, Random
BLAS.set_num_threads(1)
const FOLDER, SECONDS = ARGS[1], parse(Float64, ARGS[2])
column(name) = collect(reinterpret(Float64, read(joinpath(FOLDER, name))))
include(joinpath(FOLDER, "plr.jl"))
include(joinpath(FOLDER, "aipw.jl"))

function series(noise_t, noise_y)
    t, y = zeros(length(noise_t)), zeros(length(noise_y))
    for i in 2:length(t)
        t[i] = 0.5t[i-1] + 0.3y[i-1] + noise_t[i]
        y[i] = 0.5t[i] + 0.4y[i-1] + noise_y[i]
    end
    return t, y
end

# As temporalcv.newey_west_se: Bartlett weights, divided by n
function hac(x, bandwidth)
    n, u = length(x), x .- sum(x) / length(x)
    total = dot(u, u)
    for k in 1:bandwidth
        total += 2 * (1 - k / (bandwidth + 1)) * dot(view(u, 1:n-k), view(u, k+1:n))
    end
    return sqrt(total) / n
end

function fastest(call)
    call()
    best, stop = Inf, time() + SECONDS
    while isinf(best) || time() < stop
        best = min(best, @elapsed call())
    end
    return best
end

report(task, call, (first, second)) = println(join((task, fastest(call), first, second), ","))

let t = column("noise_t"), y = column("noise_y")
    report("series", () -> series(t, y), last.(series(t, y)))
end
for size in ("small", "large")
    Y, T = column("$(size)_Y"), column("$(size)_T")
    X = reshape(column("$(size)_X"), length(Y), :)
    report("plr_$size", () -> plr(Y, T, X), plr(Y, T, X))
end
let x = column("scores")
    report("hac", () -> hac(x, 36), (hac(x, 36), 0.0))
end

Forest = @load RandomForestRegressor pkg=DecisionTree verbosity=0
ForestClassifier = @load RandomForestClassifier pkg=DecisionTree verbosity=0
let Y = column("binary_Y"), T = Int.(column("binary_T"))
    X = DataFrame(reshape(column("binary_X"), length(Y), :), :auto)
    shape = (n_trees=100, min_samples_leaf=10, sampling_fraction=1.0, n_subfeatures=-1)
    dml = DoubleML(propensity_model=ForestClassifier(; shape...), outcome_model=Forest(; shape...))
    fit = fit_dml(dml, X, T, Y)
    report("forests", () -> fit_dml(dml, X, T, Y), (fit.ate, fit.se))
end
