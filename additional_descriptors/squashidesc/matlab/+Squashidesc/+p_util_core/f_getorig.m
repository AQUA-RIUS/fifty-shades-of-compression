function [ x_v, sr_hz ] = f_getorig( original_s )

  %% [ x_v, sr_hz ] = f_getorig( original_s )
  %   
  %   Get the original sound. 
  %   
  %   Author: Rémi Mignot, IRCAM, 2026. 
  %         
  %   This file is part of Squashidesc module, 
  %   supported by the AQUA-RIUS project (ANR-22-CE23-0022).
  %   
  
  % Full file path
  dspath_k  = f_dspath(); 
  ori_sound_path_k = [ dspath_k, '/', original_s.file_k ]; 
  
  % problem with aiff: 
  [ dir_k, file_k, ext_k ] = fileparts( ori_sound_path_k );
  if strcmp( ext_k, '.aif' )
    ori_sound_path_k = [ dir_k '/' file_k '.wav' ]; 
  end
  
  % Extract the sound (mono)
  [ x_v, sr_hz ]    = shadoks.f_wavread( ori_sound_path_k ); 
  x_v   = mean( x_v, 2 );   
  
  % DC removal
  fc    = 20;      
  [b,a] = butter( 2, fc / (sr_hz/2), 'high');
  x_v   = filter( b, a, x_v );  
end
