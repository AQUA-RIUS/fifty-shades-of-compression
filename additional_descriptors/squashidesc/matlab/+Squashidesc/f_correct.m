function [ x_v, y_v, g_v, filter_s ] = f_correct( x_v, y_v, sr_hz, g_v, dispshift_b )

  %% [ x_v, y_v, g_v ] = f_correct( x_v, y_v, sr_hz, g_v )
  %   
  %   Remove the first samples (because of problems sometimes) -> 50ms.  
  %   and correct the time shift, if any. 
  %     
  %   g_v (if any) must be aligned with x_v. 
  %   
  %   Author: Rémi Mignot, IRCAM, 2026. 
  %   
  %   This file is part of Squashidesc module, 
  %   supported by the AQUA-RIUS project (ANR-22-CE23-0022).
  %   
  squash   = bourache.f_import( @Squashidesc ); 
  if ~exist( 'g_v', 'var' ) 
    g_v = NaN; 
  end
    
  % Apply a DC removal 
  fc    = 20;      
  [b,a] = butter( 2, fc / (sr_hz/2), 'high');
  y_v   = filtfilt(b, a, y_v );
  x_v   = filtfilt(b, a, x_v );
  
  % Remove the first samples, because at the start (sometimes)
  rmshift_ms  = 50; 
  rmshift_spl = floor(rmshift_ms*sr_hz/1000); 
  y_v( 1:rmshift_spl ) = [];
  x_v( 1:rmshift_spl ) = [];
  if ~isnan( g_v )
    g_v( 1:rmshift_spl ) = [];
  end
  
  % Filter correction, of x_v, on y_v.
  [ x_v, filter_s ] = squash.fp_cncl_filter( x_v, y_v, sr_hz );  
  
  % Cancel the shift
  [ x_v, y_v, lag, g_v ] = squash.fp_cncl_shft( x_v, y_v, 200, sr_hz, g_v );
  if lag ~= rmshift_spl && dispshift_b
    lag = lag - rmshift_spl; 
    fprintf( '\nFOUND SHIFTED: %i (spl) (%2.2f ms)\n', lag, lag/sr_hz*1000 );
  end  
  
  % Check: 
%   [~,~, lag] = f_cncl_shft( x_v, y_v, 10, sr_hz ); 
%   assert( lag == 0 ); 
end


