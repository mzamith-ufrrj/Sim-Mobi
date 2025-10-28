#! /bin/bash

# cmdline arg $2 -> TRAIN / PARSET / POLICY / PARSEP

max_ticks=50
population=5000
social_thres=0.1
max_runs=30
dir="output"
pjobs=12
ci=95
lnmin=(0.1 0.2 0.3 0.4 0.5 0.6 0.7 0.8 0.9)
lumax=(0.1 0.2 0.3 0.4 0.5 0.6 0.7 0.8 0.9)
lparams=(0.44_0.37_0.19)
lpoltype=(market pref)
lpolintensity=(0.0 0.1 0.2 0.3 0.4 0.5 0.6 0.7 0.8 0.9 1.0)

if [ "$1" == "TRAIN" ]; then
	# Create simulation output dir
	if [ -d "$dir" ]; then
	    echo "Dir already exists."
	    a=1
	    bkp_old="${dir}-${a}"
	    while [ -d "$bkp_old" ]; do
		((a++))
		bkp_old="${dir}-${a}"
	    done
	    mv "$dir" "$bkp_old"
	fi
	mkdir "$dir"

	# Executa simulacoes
	parallel -j $pjobs python3 elenas2021.py \
		--max_ticks $max_ticks \
		--run {1} \
		--nmin {2} \
		--umax {3} \
		--population $population \
		--popparams {4} \
		--social_thres $social_thres \
		--logfile ./$dir/logfile-nmin{2}-umax{3}-params{4}-{1} \
		--outfile ./$dir/result-nmin{2}-umax{3}-params{4}-{1} \
		::: $(seq 1 $max_runs) \
		::: ${lnmin[@]} \
		::: ${lumax[@]} \
		::: ${lparams[@]}

elif [ "$1" == "PARSET" ]; then
	# remove previous files
	rm -rf ./${dir}/mse-heat-params* ./${dir}/best-nmin-umax-params*
	# run nmin umax selection
	for param in "${lparams[@]}"; do
		best=""
		bestn=0.0
		bestu=0.0
		for nmin in "${lnmin[@]}"; do
			for umax in "${lumax[@]}"; do
				mean=0.0
				for run in $(seq 1 $max_runs); do
					# read value from file
					val=$(head -n 1 "./${dir}/result-nmin${nmin}-umax${umax}-params${param}-${run}")
					# acumulate to mean
					mean=$(awk -v m="$mean" -v v="$val" -v r="$max_runs" 'BEGIN {print m + (v/r)}')
				done
				echo "${nmin} ${umax} ${mean}" >> ./${dir}/mse-heat-params$param
				
				# check for the best (lowest) mean mse
				if [[ -z "$best" ]]; then
					best=$mean
					bestn=$nmin
					bestu=$umax
				else
					isless=$(awk -v a="$mean" -v b="$best" 'BEGIN {print (a < b) ? 1 : 0}')
					if [[ $isless -eq 1 ]]; then
						best=$mean
						bestn=$nmin
						bestu=$umax
					fi
				fi
			done
		done
		echo "${bestn} ${bestu}" > ./${dir}/best-nmin-umax-params$param
		python3 heatmap.py ./${dir}/mse-heat-params$param
	done

elif [ "$1" == "POLICY" ]; then
	# run policy simulations using best nmin and umax
	parallel -j $pjobs python3 elenas2021.py \
		--max_ticks $max_ticks \
		--run {1} \
		--policy \
		--poltype {2} \
		--polintensity {3} \
		--population $population \
		--popparams {4} \
		--social_thres $social_thres \
		--logfile ./$dir/logfile-pol-{2}-intensity{3}-params{4}-{1} \
		--outfile ./$dir/result-pol-{2}-intensity{3}-params{4}-{1} \
		::: $(seq 1 $max_runs) \
		::: ${lpoltype[@]} \
		::: ${lpolintensity[@]} \
		::: ${lparams[@]}

elif [ "$1" == "PARSEP" ]; then
	# remove previous files
	rm -rf ./${dir}/final-result*
	# parse policy results
	for param in "${lparams[@]}"; do
		for poltype in "${lpoltype[@]}"; do
			for polintensity in "${lpolintensity[@]}"; do
				# calculate average and confidence interval
				(echo -ne "${polintensity}\t"; ./ci.py "./${dir}/result-pol-${poltype}-intensity${polintensity}-params${param}-*" $ci) >> ./$dir/final-result-pol-$poltype-params$param
				#(echo -n '${polintensity} '; ./ci.py './$dir/result-pol-${poltype}-intensity${polintensity}-params${param}-*' $ic) >> ./$dir/final-result-pol-$poltype-params$param
			done
		done
	done

else
	echo "Wrong argument (TRAIN, PARSET, POLICY or PARSEP)"
fi
