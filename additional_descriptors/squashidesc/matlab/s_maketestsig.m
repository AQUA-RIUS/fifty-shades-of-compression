%% s_maketestsig
% 
%   Make a test signal. 
%   
%   Author: Rémi Mignot, IRCAM, 2026. 
%     
%   This file is part of Squashidesc module, 
%   supported by the AQUA-RIUS project (ANR-22-CE23-0022).
%   

% To estimate Tatt and Trel (vmin, vmax, vmin). 
vmax  = 1; 
vmin  = 10^(-40/20);
sr_hz = 44100; 
Talt_sec = 30;
Nalt  = Talt_sec*sr_hz; 
t_v   = (0:Nalt-1)/sr_hz; 
x_v   = vmin*ones( Nalt, 1 );
x_v( (t_v > 5 ) & (t_v < 10 ) ) = vmax; 

% To estimate ratio and threshold: slope
Tslp_sec = 30; 
Nalp  = Tslp_sec*sr_hz; 
s_v = 10.^( linspace( -60, 0, Nalp )' / 20 ); 
x_v = [ x_v; s_v ];
x_v = x_v .* .99; 

% wavwrite( x_v, sr_hz, 24, 'sig_test.wav' )
clf
plot( x_v )
