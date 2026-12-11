function y_v = f_loadgen( file_k, sr_hz )

  %% y_v = f_loadgen( file_k, sr_hz )
  %   
  %   Load the generated file. 
  %   
  %   Author: Rémi Mignot, IRCAM, 2026. 
  %       
  %   This file is part of Squashidesc module, 
  %   supported by the AQUA-RIUS project (ANR-22-CE23-0022).
  %   
  
  dspath_k  = f_dspath(); 
  gen_sound_path_k = [ dspath_k, '/', file_k ]; 
    
  [ y_v, sry_hz ] = shadoks.f_wavread( gen_sound_path_k );   
  
  if exist( 'sr_hz', 'var' )
    assert( sry_hz == sr_hz );  
  end
end
