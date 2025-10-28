set term post eps color enhanced 16
set encoding utf8

set xlabel "Intensidade da Política"
set ylabel "Proporção de Uso"
set grid ytics
set size 0.7,0.7
set key top left

# Gráficos
set output "resultados-market.eps"
plot \
  'output/final-result-pol-market-params0.44_0.37_0.19' using 1:2:3 with yerrorlines lw 2 lc rgb "red" title "Carro", \
  '' using 1:4:5 with yerrorlines lw 2 lc rgb "blue" title "Bicicleta", \
  '' using 1:6:7 with yerrorlines lw 2 lc rgb "green" title "Ônibus", \

set output "resultados-pref.eps"
plot \
  'output/final-result-pol-pref-params0.44_0.37_0.19' using 1:2:3 with yerrorlines lw 2 lc rgb "red" title "Carro", \
  '' using 1:4:5 with yerrorlines lw 2 lc rgb "blue" title "Bicicleta", \
  '' using 1:6:7 with yerrorlines lw 2 lc rgb "green" title "Ônibus"

