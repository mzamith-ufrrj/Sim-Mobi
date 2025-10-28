#! /bin/bash

dir="output"

nmins=(0.1 0.2 0.3 0.4 0.5 0.6 0.7 0.8 0.9)
umaxs=(0.1 0.2 0.3 0.4 0.5 0.6 0.7 0.8 0.9)
params=(0.7_0.15_0.15 0.15_0.7_0.15 0.15_0.15_0.7)

# Executa o parse
rm mse-params*
maior=0.0
for param in "${params[@]}"; do
	for nmin in "${nmins[@]}"; do
		for umax in "${umaxs[@]}"; do
			media=0.0
			for run in {1..30}; do
				# pega o último campo da última linha
				val=$(tail -n 1 "./${dir}/result-nmin${nmin}-umax${umax}-params${param}-${run}" | awk '{print $NF}')
				# soma em ponto flutuante com awk
				media=$(awk -v a="$media" -v b="$val" 'BEGIN{print a+(b/30.0)}')
				#((media+=`tail -n 1 "./${dir}/result-nmin${nmin}-umax${umax}-params${param}-${run}" | awk '{print $NF}'`/30.0))
			done
			echo "${nmin} ${umax} ${media}" >> mse-params$param.txt
		done
	done
done

#parallel -j 12 python3 elenas2021.py \
#	--max_ticks 50 \
#	--run {1} \
#	--nmin {2} \
#	--umax {3} \
#	--population 1000 \
#	--poptype normal \
#	--popparams {4} \
#	--social_thres 0.1 \
#	--logfile ./$dir/logfile-nmin{2}-umax{3}-params{4}-{1} \
#	--outfile ./$dir/result-nmin{2}-umax{3}-params{4}-{1} \
#	::: {1..30} \
#	::: 0.1 0.2 0.3 0.4 0.5 0.6 0.7 0.8 0.9 \
#	::: 0.1 0.2 0.3 0.4 0.5 0.6 0.7 0.8 0.9 \
#	::: 0.7_0.15_0.15 0.15_0.7_0.15 0.15_0.15_0.7
