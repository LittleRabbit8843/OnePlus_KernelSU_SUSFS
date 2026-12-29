#!/usr/bin/env python3
import sys
p = sys.argv[1]
s = open(p, encoding="utf-8", newline="\n").read()
old_goto = "\t\tgoto bad_version;"
new_goto = '\t\tpr_info_ratelimited("ace5-modversions-relax: %s %s crc %x != %lx allowing\\n", info->name, symname, crcval, versions[i].crc);\n\t\treturn 1;'
old_label = 'bad_version:\n\tpr_warn("%s: disagrees about version of symbol %s\\n", info->name, symname);\n\treturn 0;\n}'
assert s.count(old_goto) == 1, "goto bad_version count mismatch"
assert s.count(old_label) == 1, "bad_version label block count mismatch"
s = s.replace(old_goto, new_goto, 1).replace(old_label, "}", 1)
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("ace5_relax_version.py: patched kernel/module/version.c successfully")
