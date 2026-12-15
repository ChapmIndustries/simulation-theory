OPENQASM 3.0;
include "stdgates.inc";
gate sxdg _gate_q_0 {
  s _gate_q_0;
  h _gate_q_0;
  s _gate_q_0;
}
gate xx_plus_yy(p0, p1) _gate_q_0, _gate_q_1 {
  rz(p1) _gate_q_0;
  sdg _gate_q_1;
  sx _gate_q_1;
  s _gate_q_1;
  s _gate_q_0;
  cx _gate_q_1, _gate_q_0;
  ry((-0.5)*p0) _gate_q_1;
  ry((-0.5)*p0) _gate_q_0;
  cx _gate_q_1, _gate_q_0;
  sdg _gate_q_0;
  sdg _gate_q_1;
  sxdg _gate_q_1;
  s _gate_q_1;
  rz(-p1) _gate_q_0;
}
gate rzz(p0) _gate_q_0, _gate_q_1 {
  cx _gate_q_0, _gate_q_1;
  rz(p0) _gate_q_1;
  cx _gate_q_0, _gate_q_1;
}
bit[4] c;
qubit[4] q;
x q[1];
x q[2];
xx_plus_yy(0.8852577693911652, 0) q[0], q[1];
xx_plus_yy(0.8852577693911652, 0) q[2], q[3];
xx_plus_yy(0.8852577693911652, 0) q[1], q[2];
rz(1.1065722117389565) q[0];
rz(0.2213144423477913) q[1];
rz(0.6639433270433739) q[2];
rz(-0.2213144423477913) q[3];
rzz(0.8852577693911652) q[0], q[1];
rzz(0.4426288846955826) q[0], q[2];
rzz(0.4426288846955826) q[1], q[2];
xx_plus_yy(0.8852577693911652, 0) q[0], q[1];
xx_plus_yy(0.8852577693911652, 0) q[2], q[3];
xx_plus_yy(0.8852577693911652, 0) q[1], q[2];
c[0] = measure q[0];
c[1] = measure q[1];
c[2] = measure q[2];
c[3] = measure q[3];
