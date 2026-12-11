function [ y_v, Gout_v ] = f_compress( x_v, sr_hz, varargin )

  %% [ y_v, Gout_v ] = f_compress( x_v, sr_hz, varargin )
  %   
  %   Standard compression (for a test). 
  % 
  %   Author: Rémi Mignot, IRCAM, 2026. 
  % 
  %   This file is part of Squashidesc module, 
  %   supported by the AQUA-RIUS project (ANR-22-CE23-0022).
  %   

  % Get the default parameters 
  param_s = f_compressor_getparam( varargin{:} );
  
  % get the parameters
  att_time = param_s.att_time_ms / 1000;
  rel_time = param_s.rel_time_ms / 1000;
  thre_db  = param_s.thre_db;
  ratio    = param_s.ratio;
  norm_db  = param_s.norm_db; 
  snr_db   = param_s.snr_db;
    

  % prepare coefficients...
  Aa        = exp( -1./( att_time* sr_hz) );
  Ar        = exp( -1./( rel_time* sr_hz) );
  alpha     = 1/ratio;
  S         = db2mag( thre_db );
  K         = S^(1 - alpha);
  
  
  % Normalisation of x to norm_db
  norm_x_in = sqrt( mean(x_v.^2) );
  gain_norm = db2mag( norm_db )  / norm_x_in;
  x_v       = x_v * gain_norm;


  % Instantaneous energy of the input signal
  absx2     = abs( x_v ).^2;


  % ----- Non-Linear Filtering ----
  pow_x_buff = f_compressor_NLFilter( absx2, Aa, Ar );


  % Energy to amplitude
  amp_x_buff = pow_x_buff .^ ( 1/2);


  % Apply the characteristic -> g_y 
  amp_y_buff    = amp_x_buff;
  I             = find( amp_x_buff>S );
  amp_y_buff(I) = K * amp_x_buff( I ).^alpha; 
  amp_y_buff    = amp_y_buff/K;


  % Get the time-varying gain to apply to y
  Gcomp_v = amp_y_buff ./( amp_x_buff +eps );
  y_v     = Gcomp_v.*x_v;

  
  % Renormalization
  Grenorm = 1 / ( sqrt(mean(y_v.^2)) * gain_norm );   
  y_v     = Grenorm * y_v;
  
  % Total gain... 
  Gout_v = Gcomp_v * Grenorm * gain_norm;   
  
  
  % Add a noise... 
  n_y     = length( y_v );
  norm_y  = sqrt( sum( y_v.^2 )/ n_y );
  y_v     = y_v +  10^(-snr_db/20) * norm_y * randn( size(y_v) ); 
end


% -------------------------------------------------------------------------
% Sub-Function: Non-Linear filtering...
function pow_x_buff = f_compressor_NLFilter( absx2, Aa, Ar )
  
  % allocation of the buffer
  pow_x_buff  = zeros( size( absx2 ) );

  % Loop over each sample, for the filtering
  n_samples   = length( absx2 );
  pow_x_old   = mean( absx2 );
  for isample = 1:n_samples  
    absx_i = absx2( isample );

    % 2 linear filtering
    pow_a = Aa*pow_x_old + ( 1-Aa )*absx_i;
    pow_r = Ar*pow_x_old + ( 1-Ar )*absx_i;

    % Switch between the filters
    if (absx_i >= (pow_a + absx_i ) / 2 )
      pow_x = pow_a;     
    else
      pow_x = pow_r;     
    end

    % Store into the buffer, and update the value of pow_x_old
    pow_x_buff( isample ) = pow_x;   
    pow_x_old = pow_x;  
  end
end


% -------------------------------------------------------------------------
% Sub-Function: get the defaut arguments
function params = f_compressor_getparam( params )
  
  params = beealt_adddeffield( params, 'att_time_ms',  100    );
  params = beealt_adddeffield( params, 'rel_time_ms',  100    );
  params = beealt_adddeffield( params, 'thre_db',  -60    );
  params = beealt_adddeffield( params, 'ratio',     1.5   );
  params = beealt_adddeffield( params, 'norm_db',  -20    );
  params = beealt_adddeffield( params, 'snr_db',  +Inf    );
end
