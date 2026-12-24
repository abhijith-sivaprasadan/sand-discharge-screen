% Gate 6 tool D: radial unit cell with pdepe (m = 1). Run in MATLAB R2024b; writes crosscheck_D.csv.
% Same inputs as gates/GATE6_SPEC.md. Do not tune anything to match the Python numbers.
ri = 0.020; R = 0.100; rhoc = 1.5e6; T0 = 600; Tf = 300; k = 0.5;
cases = [0, 6.8e-4];                      % contact resistance Rc [m2K/W]; 0 -> Dirichlet at the wall
Etot = rhoc*pi*(R^2-ri^2)*(T0-Tf);
r = ri + (R-ri)*linspace(0,1,401).^1.5;   % graded mesh
res = [];
for Rc = cases
    t = linspace(0, 4*3600, 2001);
    sol = pdepe(1, @(x,t,u,dudx) deal(rhoc, k*dudx, 0), @(x) T0, ...
                @(xl,ul,xr,ur,t) bc(xl,ul,xr,ur,t,Rc,Tf), r, t);
    T = sol(:,:,1);
    E = zeros(numel(t),1);
    for i = 1:numel(t)
        E(i) = rhoc*2*pi*trapz(r, r.*(T0 - T(i,:)));
    end
    res = [res; [repmat(Rc,numel(t),1), t(:), E/Etot]]; %#ok<AGROW>
end
writematrix(res, 'crosscheck_D.csv');      % columns: Rc, t_s, delivered_fraction
function [pl,ql,pr,qr] = bc(~,ul,~,~,~,Rc,Tf)
    if Rc == 0, pl = ul - Tf; ql = 0; else, pl = -(ul - Tf)/Rc; ql = 1; end
    pr = 0; qr = 1;                        % adiabatic outer face
end
