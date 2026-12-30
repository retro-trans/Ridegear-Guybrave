.set noreorder
lbu $t0,0($a0)
nop
addiu $t1,$t0,-160
sltiu $t1,$t1,64
bne $t1,$zero,english
nop
addiu $sp,$sp,-24
sw $ra,16($sp)
j 0x800674f4
nop
english:
addiu $v0,$sp,272
move $t2,$v0
addiu $t3,$v0,48
clear:
sw $zero,0($t2)
addiu $t2,$t2,4
bne $t2,$t3,clear
nop
move $t2,$zero
back:
sltiu $t1,$t0,192
beq $t1,$zero,pair
slti $t1,$t2,-240
bne $t1,$zero,end
nop
addiu $a0,$a0,-2
lbu $t0,0($a0)
j back
addiu $t2,$t2,-16
pair:
andi $t0,$t0,31
sll $t3,$t0,7
sll $t4,$t0,6
addu $t3,$t3,$t4
sll $t4,$t0,3
addu $t3,$t3,$t4
lbu $t4,1($a0)
addiu $t3,$t3,-48
addu $t3,$t3,$t4
sltiu $t4,$t3,6400
beq $t4,$zero,end
addiu $t4,$zero,80
.word 0x016c001b
nop
nop
mflo $t5
mfhi $t6
letter:
sll $t5,$t5,4
lui $t7,0x8001
addiu $t7,$t7,0x2100
addu $t7,$t7,$t5
lbu $t8,15($t7)
slti $t1,$t2,-8
bne $t1,$zero,next
addiu $t9,$zero,8
subu $t9,$t9,$t2
move $a1,$v0
addiu $a2,$v0,30
addiu $t0,$v0,32
row:
lbu $a3,0($t7)
lbu $t3,0($a1)
bltz $t9,right
nop
sllv $a3,$a3,$t9
j merge
nop
right:
subu $t4,$zero,$t9
srlv $a3,$a3,$t4
merge:
# Keep bit 16 for the diagonal shadow from the previous strip.
lbu $t4,0($t0)
srl $t1,$a3,16
or $t4,$t4,$t1
sb $t4,0($t0)
addiu $t0,$t0,1
srl $t4,$a3,8
or $t4,$t4,$t3
sb $t4,0($a1)
lbu $t3,1($a1)
addiu $t7,$t7,1
or $t4,$t3,$a3
sb $t4,1($a1)
addiu $a1,$a1,2
bne $a1,$a2,row
nop
next:
addu $t2,$t2,$t8
slti $t1,$t2,16
beq $t1,$zero,end
move $t5,$t6
bgez $t6,letter
addiu $t6,$zero,-1
addiu $a0,$a0,2
lbu $t0,0($a0)
nop
addiu $t1,$t0,-160
sltiu $t1,$t1,32
bne $t1,$zero,pair
nop
end:
j 0x80012840
nop
