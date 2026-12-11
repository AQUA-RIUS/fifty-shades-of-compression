function [ xh_v, filter_s ] = fp_cncl_filter( x_v, y_v, sr_hz )

  %% [ xh_v, filter_s ] = fp_cncl_filter( x_v, y_v, sr_hz )
  %   
  %   Correction of the spectral of x to y, 
  %   to correct a possible EQ. 
  %   
  %   Author: Rémi Mignot, IRCAM, 2026. 
  % 
  %   This file is part of Squashidesc module, 
  %   supported by the AQUA-RIUS project (ANR-22-CE23-0022).
  %   
  squash   = bourache.f_import( @Squashidesc ); 
  
  % ------------------------------------------------------------
  % Spectrogram parameters
  clear stft_param_s
  stft_param_s.win_size_msec  = 100; 
  stft_param_s.hop_size_msec  = 50;   
  stft_param_s.padd_flag      = 0; 
  % stft_param_s.bi_flag_b      = false;
  
  stft_param_s  = farou.divers.f_convSplSize( stft_param_s, sr_hz );   
  data_s = farou.stft.f_getStftData( stft_param_s );
  
  
  % ------------------------------------------------------------
  % Spectrogram
  X_m = farou.stft.f_stft( x_v, data_s );
  Y_m = farou.stft.f_stft( y_v, data_s );  
  % Rk: 
  % - normally, no need to use the farou.stft, a standard spectrogram 
  %   should work well. 
    
  % Normalisation (the gain is not considered)
  Xn_m = bsxfun( @rdivide, X_m, sqrt( mean( abs(X_m).^2 ) ) ); 
  Yn_m = bsxfun( @rdivide, Y_m, sqrt( mean( abs(Y_m).^2 ) ) ); 
  
  % Averaged spectrograms in db
  Xdb_v = mean( db(Xn_m), 2 );
  Ydb_v = mean( db(Yn_m), 2 );
  
  
  % ------------------------------------------------------------
  % Get the estimated transfer function H = Y/X
  Hdb_v = Ydb_v - Xdb_v; 
  Habs_v = 10.^( Hdb_v / 20 ); 
  
  % Get the minimal phasis impulse response. 
  H_v   = farou.signal.f_minphi( Habs_v ); 
  h_v   = ifft( H_v ); 
   
  % ARMA optimisation
  param_s.method_k = 'prony'; 
  [ b_v, a_v ] = farou.filtid.f_stdARMA( h_v, 64, 64, param_s ); 
  
  
  % ------------------------------------------------------------
  % Filter x to fit its spectral envelope on y. 
  xh_v  = filter( b_v, a_v, x_v );   
 

  % ------------------------------------------------------------
  % Prepare the output structure to check (optional). 
  n_dft   = data_s.dft_size; 
  n_spec  = floor( n_dft/2 )+1;
  Habs_v  = Habs_v( 1:n_spec );
  fhz_v   = (0:n_spec-1)/ n_dft * sr_hz;   
  
  filter_s.a_v    = a_v; 
  filter_s.b_v    = b_v; 
  filter_s.Habs_v = Habs_v; 
  filter_s.fhz_v  = fhz_v; 
end
