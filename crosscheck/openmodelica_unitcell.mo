// Gate 6 tool E (OpenModelica): radial finite-volume unit cell. Simulate 0..14400 s, output the variable `frac`.
// Set Rc = 0 for the Dirichlet case (very small value 1e-9 is used instead to keep the model well posed).
model UnitCell
  parameter Integer N = 400;
  parameter Real ri = 0.020, R = 0.100, rhoc = 1.5e6, T0 = 600, Tf = 300, k = 0.5;
  parameter Real Rc = 6.8e-4 "m2K/W; use 1e-9 for the Dirichlet case";
  parameter Real dr = (R - ri)/N;
  Real T[N](each start = T0, each fixed = true);
  Real frac "delivered energy / total";
protected
  parameter Real rf[N+1] = {ri + dr*(i-1) for i in 1:N+1};
  parameter Real V[N] = {Modelica.Constants.pi*(rf[i+1]^2 - rf[i]^2) for i in 1:N};
  parameter Real Etot = rhoc*sum(V)*(T0 - Tf);
  parameter Real Gin = 2*Modelica.Constants.pi*ri/(Rc + 0.5*dr/k);
  Real q[N+1] "heat flow into cell boundary, W/m";
equation
  q[1] = Gin*(Tf - T[1]);
  for i in 2:N loop
    q[i] = 2*Modelica.Constants.pi*k*rf[i]/dr*(T[i-1] - T[i]);
  end for;
  q[N+1] = 0;
  for i in 1:N loop
    rhoc*V[i]*der(T[i]) = q[i] - q[i+1];
  end for;
  frac = rhoc*sum(V[i]*(T0 - T[i]) for i in 1:N)/Etot;
end UnitCell;
