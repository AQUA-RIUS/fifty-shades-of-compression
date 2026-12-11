function fp_clckcllbck(~, ~, x_v, y_v, filename_kc, pltp_s)

  %% fp_clckcllbck(~, ~, x_v, y_v, filename_kcc)
  %   
  %   Callback to display the clicked sound, and listen to it... 
  %   
  %   Author: Rémi Mignot, IRCAM, 2026. 
  %   Acknowledgment: thank you chatGPT. 
  %     
  %   This file is part of Squashidesc module, 
  %   supported by the AQUA-RIUS project (ANR-22-CE23-0022).
  %   
  squash = bourache.f_import( @Squashidesc ); 
  squash_ucore = squash.p_util_core; 
  squash_udisp = squash.p_util_disp; 
  
  % Click position
  cp = get(gca, 'CurrentPoint');
  pt = cp(1,1:2);

  % Closest point... 
  d = (x_v - pt(1)).^2 + (y_v - pt(2)).^2;
  [~, idx] = min(d);

  % Display
  fprintf('Index: %d, File: %s\n', idx, filename_kc{idx});
  
  
  % ----------------------------------------------------------------------------
  % Get the filepath... etc... 
  path_s      = squash_ucore.f_getpath(); 
  file_name_k = filename_kc{idx};   
  name_s      = squash_udisp.fp_split_names( file_name_k ); 
  
  ori_path_pth  = path_s.audio_dir_ori_pth + name_s.snd_name_k + '.wav'; 
  [ x_v, sr_hz ] = shadoks.f_wavread( ori_path_pth.M_path() ); 
  x_v   = mean( x_v, 2 );   
  
  y_v   = squash_ucore.f_loadgen( file_name_k, sr_hz ); 
  
  % Process the gain estimation... 
  param_s.win_opt_k         = pltp_s.meth_k;   
  param_s.tau_ms            = pltp_s.tau_ms;   
  param_s.filt_siz_ms       = pltp_s.tau_ms;   
  param_s.filt_neg_siz_ms   = pltp_s.tau_ms;
  
  [ x_v,  y_v ] = squash.f_correct(  x_v, y_v, sr_hz, NaN, false );
  [ xg_v, g_v ] = squash.f_decomp(   x_v, y_v, sr_hz, param_s );   
  rig_v = (y_v-xg_v)./g_v; 
  
  % Compute the descriptors, and display
  desc_s = squash.f_COMPUTE_ALL_DESC( x_v, y_v, sr_hz ); 
  [ ~,~, prnt_desc_k ] = squash_ucore.fp_printdesc( desc_s, fieldnames(desc_s) ); 
  disp( prnt_desc_k )
  

  % Plot: x, y, xg, etc... to figure 2  
  figure(2)
  clf
  squash_udisp.fp_print_sig(  x_v, y_v, xg_v, g_v, NaN, sr_hz );
  setappdata(0, 'data_c', { x_v, y_v, xg_v, g_v, NaN, sr_hz, rig_v } );  
  
  figure(1)
end
