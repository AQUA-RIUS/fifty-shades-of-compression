function h = fp_plotcmppts( k, plt_data_s, siz, light, pltp_s, above_b )

  %% h = fp_plotcmppts( k, plt_data_s, siz, light, pltp_s, above_b )
  %   
  %   Plot the data for one compressor. 
  %   
  %   Author: Rémi Mignot, IRCAM, 2026. 
  %     
  %   This file is part of Squashidesc module, 
  %   supported by the AQUA-RIUS project (ANR-22-CE23-0022).
  %   
  squash = bourache.f_import( @Squashidesc ); 
  squash_udisp = squash.p_util_disp; 
  
  idx = find(plt_data_s.ic_v == k);
  
  if strcmp( plt_data_s.choice_k, 'lhs' )
    idx = idx( plt_data_s.gen_num(idx) < 64 ); 
  elseif strcmp( plt_data_s.choice_k, 'swp' )
    idx = idx( plt_data_s.gen_num(idx) > 99 ); 
  end
  
  if exist( 'above_b', 'var' ) && above_b
        z_v = ones(size(plt_data_s.x_v))*2; 
  else  z_v = plt_data_s.z_v; 
  end
  
  col = plt_data_s.cmap_m(k,:) * light;
  h   = scatter3( ...
          plt_data_s.x_v(idx), ...
          plt_data_s.y_v(idx), ...
          z_v(idx),  ...
          siz, ...
          'Marker', plt_data_s.mark_kc{ k }, ...
          'MarkerFaceColor', col, ...
          'MarkerEdgeColor', col );
        
  % set the callback on click
  set(h, 'ButtonDownFcn', @(src,event) ...  
        squash_udisp.fp_clckcllbck(src, event, plt_data_s.x_v, ...
                                 plt_data_s.y_v, ...
                                 plt_data_s.Filename, ...
                                 pltp_s ) );
                                
  axis( [ min(plt_data_s.x_v), max(plt_data_s.x_v), ...
          min(plt_data_s.y_v), max(plt_data_s.y_v) ] )
        
  view(2) 
  grid on
end
