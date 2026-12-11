function y_v = fp_filteropt( x_v, sr_hz, param_s )

  %% y_v = fp_filteropt( x_v, sr_hz, param_s )
  %   
  %   Special filtering for the compressor gain prediction. 
  % 
  %   Author: Rémi Mignot, IRCAM, 2026. 
  % 
  %   This file is part of Squashidesc module, 
  %   supported by the AQUA-RIUS project (ANR-22-CE23-0022).
  %   
  squash   = bourache.f_import( @Squashidesc ); 
  
  % Default parameters
  def_param_s.win_opt_k   = 'asym';    %  spl, asym, ar

  % smpl & asym
  def_param_s.win_opt_c   = {}; 
  def_param_s.square_b    = false; 

  % smpl
  def_param_s.filt_siz_ms = 10; 

  % asym
  def_param_s.filt_neg_siz_ms = 10; 
  def_param_s.filt_pos_siz_ms = 2; 

  % ar
  def_param_s.tau_ms = 10; 

  % Set the default parameters
  param_s = bourache.f_adddeffield( param_s, def_param_s ); 


  switch param_s.win_opt_k

    % Symetrical filtering
    case 'smpl'  
      filt_siz_ms   = param_s.filt_siz_ms; 
      filt_siz_spl  = floor(  filt_siz_ms * sr_hz / 1000 /2 )*2+1; 
      B_v = farou.window.f_optWind( 'hann', filt_siz_spl, 'norm1', 'symmetric', ...
                                    param_s.win_opt_c{:} ); 

      if param_s.square_b
        B_v = B_v.^2;
        B_v = B_v ./ sum(abs(B_v));
      end
      y_v = F_filterPlus( x_v, B_v, 'center', 'periodic' );


    % Asymetrical filtering
    case 'asym'  
      fh_conv_spl = @(x) floor( x * sr_hz / 1000 ); 
      nneg    = fh_conv_spl( param_s.filt_pos_siz_ms ); 
      npos    = fh_conv_spl( param_s.filt_neg_siz_ms );     
      ntot    = nneg+npos+1; 
      asymfac = (nneg/(ntot-1))*2-1;

      opt_c = { 'norm1', 'symmetric', 'win_asym', asymfac };     
      B_v = farou.window.f_optWind( 'hann', ntot, opt_c{:}, ...
                                    param_s.win_opt_c{:} );     
      if param_s.square_b
        B_v = B_v.^2;
        B_v = B_v ./ sum(abs(B_v));
      end
      y_v = farou.filter.f_filterPlus( x_v, B_v, nneg+1, 'mirrorred' );


    % Autoregressive filtering
    case 'ar'     
      tau_ms  = param_s.tau_ms; 
      a       = exp( -1/(sr_hz * tau_ms/1000) ); 
      y_v     = filter( 1-a, [ 1 -a ], x_v );

    otherwise
      error( 'unknown option' );

  end
end
