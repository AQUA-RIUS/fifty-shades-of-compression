function out = f_COMPUTE_ALL_DESC( x_v, y_v, sr_hz ) 

  %% out = f_COMPUTE_ALL_DESC( x_v, y_v, sr_hz ) 
  % 
  %   Computation ALL the descriptors. 
  %   
  %   Author: Rémi Mignot, IRCAM, 2026. 
  %         
  %   This file is part of Squashidesc module, 
  %   supported by the AQUA-RIUS project (ANR-22-CE23-0022).
  %   
  squash   = bourache.f_import( @Squashidesc ); 
  desc_s = struct(); 
  
  % ============================================================================
  % Standard descriptor
  desc_s = squash.f_cmpt_std_desc( y_v, sr_hz, desc_s );
    
  % ============================================================================
  % Correction of the signals (1st samples, fitering and time synchronisation)
  [ xc_v, yc_v, ~, filter_s ] = squash.f_correct( x_v, y_v, sr_hz, NaN, false );
    
  % ============================================================================
  % Squashiness, residuals, etc.    
  desc_s = squash.f_SQUASHINESS( xc_v, yc_v, sr_hz, desc_s ); 
    
  % ============================================================================
  % Additional descriptors on the filter (spectral envelope comparison)
  desc_s = squash.fp_filterdesc( x_v, filter_s, desc_s ); 
  
  % ============================================================================
  % IRCAM Descriptors 
  % desc_s = squash.fp_IRCAMDescriptor( y_v, sr_hz, desc_s ); 
   
  % Out... 
  out = desc_s; 
end
