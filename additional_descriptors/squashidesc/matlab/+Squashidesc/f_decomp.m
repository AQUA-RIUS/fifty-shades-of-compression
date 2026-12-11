function [ xg_v, g_v, yd_v ] = f_decomp( x_v, y_v, sr_hz, varargin )

  %% [ xg_v, g_v, yd_v ] = f_decomp( x_v, y_v, sr_hz, param_s )
  %   
  %   Try to cancel the compression, assuming a standard gain on x_v. 
  %   
  %   Author: Rémi Mignot, IRCAM, 2026. 
  %     
  %   This file is part of Squashidesc module, 
  %   supported by the AQUA-RIUS project (ANR-22-CE23-0022).
  %   
  squash   = bourache.f_import( @Squashidesc ); 
  
  % Get the parameters (see below)
  param_s = fp_getparam( varargin{:} ); 
  
  % Gain Prediction
  xyf_v = squash.fp_filteropt( x_v.*y_v, sr_hz, param_s );
  xxf_v = squash.fp_filteropt( x_v.*x_v, sr_hz, param_s );
  g_v   = xyf_v ./ ( xxf_v + 10^(-13) ); 
  
  % Gain application on x, to appriximate the output y. 
  xg_v  = g_v .* x_v;  
  
  % "Decompression" of y
  yd_v  = y_v ./ g_v;
end


% ------------------------------------------------------------------------------
function param_s = fp_getparam( param_s )
  if nargin == 0
    param_s = struct();
  end

  % PARAMETERS 
  def_param_s.win_opt_k   = 'ar'; 
  % def_param_s.win_opt_c   = { 'sqrt' }; 
  def_param_s.square_b    = true; 
  
  % smpl
  def_param_s.filt_siz_ms = 10;

  % asym 
  def_param_s.filt_neg_siz_ms = 20;
  def_param_s.filt_pos_siz_ms = 0; 

  % ar
  def_param_s.tau_ms = 50; 
    
  
  % Set default parameters if missing... 
  param_s = bourache.f_adddeffield( param_s, def_param_s );
end
