.set noreorder
# Called only from the English branch of the rasterizer.
# Input is 16 little-endian pairs plus the preceding edge column.
# Render into the first 256-byte work buffer and reuse the retail packer.
move $t0,$v0
addiu $t1,$v0,32
addiu $t2,$sp,16
move $t3,$zero
move $t4,$zero
row:
lbu $t5,0($t0)
lbu $t6,1($t0)
sll $t5,$t5,8
or $t5,$t5,$t6
lbu $t6,0($t1)
addiu $t0,$t0,2
sll $t6,$t6,16
or $t5,$t5,$t6
addiu $t1,$t1,1
addiu $v1,$zero,1
bne $s3,$v1,paint
move $t7,$s3
sltiu $v1,$t4,5
bnez $v1,paint
nop
sltiu $v1,$t4,9
bnez $v1,paint
addiu $t7,$zero,2
addiu $t7,$zero,5
paint:
ori $t8,$zero,0x8000
pixel:
and $v1,$t5,$t8
bnez $v1,store
move $t9,$t7
and $v1,$t3,$t8
beqz $v1,store
move $t9,$zero
addiu $t9,$zero,7
store:
sb $t9,0($t2)
srl $t8,$t8,1
bnez $t8,pixel
addiu $t2,$t2,1
addiu $t4,$t4,1
sltiu $v1,$t4,16
bnez $v1,row
srl $t3,$t5,1
addiu $s6,$zero,1
move $a3,$zero
move $t2,$s6
j 0x80067958
addiu $t0,$sp,-240
