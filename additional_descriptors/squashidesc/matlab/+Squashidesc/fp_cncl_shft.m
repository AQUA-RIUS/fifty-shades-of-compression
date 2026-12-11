function [ x_v, y_v, lag, g_v ] = fp_cncl_shft( x_v, y_v, maxlag_ms, sr_hz, g_v )

  %% [ x_v, y_v, lag, g_v ] = fp_cncl_shft( x_v, y_v, maxlag_ms, sr_hz [, g_v ] )
  % 
  %   Cancel the time shift between x and y, 
  %   and it adapts the length. 
  %   
  %   g (if any) must be aligned with x. 
  %   
  %   Author: Rémi Mignot, IRCAM, 2026. 
  % 
  %   This file is part of Squashidesc module, 
  %   supported by the AQUA-RIUS project (ANR-22-CE23-0022).
  %   
  if ~exist( 'g_v', 'var' ) || all( isnan( g_v ) )
        g_v = NaN; 
        g_b = false; 
  else  g_b = true; 
  end
  
  if  nargin < 3 
    maxlag_ms = 200; 
    sr_hz     = 44100; 
  end
  maxlag_spl = ceil( maxlag_ms * sr_hz / 1000 ); 
  
  % Cross correlation between x and y
  xc_v    = xcorr( x_v, y_v, maxlag_spl ); 
  
  % Get the maximum 
  [ ~, ilag ] = max( xc_v ); 
  n_v = -maxlag_spl : maxlag_spl; 
  lag = n_v( ilag ); 

  % Shift the signal to the left (x or y according to the sign). 
  if lag > 0
            x_v = x_v(  lag+1:end ); 
   if g_b,  g_v = g_v(  lag+1:end ); end 
  else      y_v = y_v( -lag+1:end ); 
  end
  
  % Adapt the length
  if length( x_v ) > length( y_v )
            x_v( length(y_v)+1:end ) = []; 
    if g_b, g_v( length(y_v)+1:end ) = []; end
    else    y_v( length(x_v)+1:end ) = []; 
  end
end
