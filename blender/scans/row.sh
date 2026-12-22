O=$1;Y=$2;shift 2;A="";for i in "$@";do A="$A $i:Idle:0.2 $i:Walk:0.45";done;PX=${PX:-230} $BP view.py $O $Y $A 2>&1 | grep -i error
