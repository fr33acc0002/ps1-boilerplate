# Captura de pilhas de todas as threads a cada SIGUSR2 (jogo rodando DENTRO do gdb; ptrace_scope=1).
# Uso: STALL_LOG=pilhas.txt gdb -q -nx -batch -x stall.gdb --args ./<EXE> --no-launcher --disc <cue> --debug-port 4370
# Atencao: no gdb, "noprint" implica "nostop"; por isso SIGUSR2 fica "stop print".
set pagination off
set confirm off
set print thread-events off
set print inferior-events off
handle SIGSEGV nostop noprint pass
handle SIGBUS nostop noprint pass
handle SIGPIPE nostop noprint pass
handle SIGUSR1 nostop noprint pass
handle SIGUSR2 stop print nopass
handle SIGTERM nostop noprint pass
handle SIGALRM nostop noprint pass
handle SIGCHLD nostop noprint pass
handle SIGINT nostop noprint pass
run
python
import gdb
import os
LOG = os.environ.get("STALL_LOG", "stall-stacks.txt")
n = 0
with open(LOG, "a") as f:
    while gdb.selected_inferior().pid != 0:
        n += 1
        try:
            out = gdb.execute("thread apply all bt 25", to_string=True)
        except gdb.error as e:
            out = "ERR %s\n" % e
        f.write("=====SAMPLE %d\n%s" % (n, out)); f.flush()
        try:
            gdb.execute("continue", to_string=True)
        except gdb.error:
            break
print("amostras:", n)
end
